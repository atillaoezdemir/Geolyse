from __future__ import annotations

import hashlib
import json
import logging
import time
from contextlib import AbstractContextManager
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from infra.db.session import get_session

from packages.core.db.models.LLMCriterionStep import LLMCriterionStep
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.PageContentEvaluationRun import PageContentEvaluationRun
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfDocument import PdfDocument
from packages.core.db.models.PdfDocumentSource import PdfDocumentSource
from packages.core.db.models.PdfLlmEvaluationRun import PdfLlmEvaluationRun
from packages.core.db.models.Project import Project
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from packages.core.db.repositories.ProjectContentEvaluationRepository import (
    ProjectContentEvaluationRepository,
)
from packages.core.db.repositories.URLContentSnapshotRepository import URLContentSnapshotRepository
from packages.core.llm_pipeline.config_service import ensure_default_llm_config

from .client import (
    LLMClient,
    LLMGeneration,
    is_retryable_provider_error,
    should_halt_provider,
)


PAGE_AGGREGATION_STEP_CODE = "pageContentAggregation"
PROJECT_AGGREGATION_STEP_CODE = "projectContentAggregation"
MAX_AGGREGATION_ATTEMPTS = 3
RETRY_DELAYS_SECONDS = (2.0, 10.0)
PROJECT_EVALUATION_COORDINATION_TIMEOUT_SECONDS = 120.0
PROJECT_EVALUATION_COORDINATION_POLL_SECONDS = 2.0
MAX_AUTOMATIC_FAILED_CACHE_RETRIES = 1

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class PageAggregationSummary:
    evaluation_run_id: UUID
    url_id: UUID
    status: str
    reused: bool
    linked_pdf_count: int
    unavailable_pdf_count: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: Decimal | None
    provider: str
    model: str
    retry_count: int
    provider_halted: bool


@dataclass(frozen=True)
class ProjectAggregationSummary:
    evaluation_run_id: UUID
    status: str
    reused: bool
    page_count: int
    unavailable_page_count: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: Decimal | None
    provider: str
    model: str
    retry_count: int


@dataclass(frozen=True)
class _PreparedPageAggregation:
    """Detached page inputs collected before its provider call begins."""

    evaluation_run_id: UUID
    rendered_prompt: str
    linked_pdf_count: int
    unavailable_pdf_count: int
    expects_pdfs: bool
    input_completeness: dict[str, object]


@dataclass(frozen=True)
class _PreparedProjectAggregation:
    """Detached project inputs collected before its provider call begins."""

    evaluation_run_id: UUID
    rendered_prompt: str
    input_completeness: dict[str, object]


@dataclass(frozen=True)
class _ProjectEvaluationCoordination:
    project_id: UUID
    input_hash: str
    pipeline_run_id: UUID | None


class ProjectEvaluationCoordinationTimeout(RuntimeError):
    """A concurrent cache owner did not finish within the bounded wait window."""


def resolve_analysis_scope(
    session: Session,
    *,
    project_id: UUID,
    limit: int,
    url_ids: list[UUID] | None,
) -> list[UUID]:
    if url_ids == []:
        return []
    stmt = (
        select(URL.id)
        .where(URL.project_id == project_id)
        .where(URL.status == URLStatus.DONE)
        .where(
            select(URLContentSnapshot.id)
            .where(URLContentSnapshot.url_id == URL.id)
            .where(URLContentSnapshot.text_content.is_not(None))
            .limit(1)
            .exists()
        )
        .order_by(URL.last_crawled.desc().nullslast(), URL.updated_at.desc())
        .limit(max(1, min(limit, 100)) if url_ids is None else max(len(url_ids), 1))
    )
    if url_ids is not None:
        stmt = stmt.where(URL.id.in_(url_ids))
    return list(session.scalars(stmt).all())


def find_eligible_pdf_document_ids(
    session: Session,
    *,
    project_id: UUID,
    url_ids: list[UUID],
) -> list[UUID]:
    if not url_ids:
        return []
    document_ids = list(
        session.scalars(
            select(PdfDocument.id)
            .join(PdfDocumentSource, PdfDocumentSource.pdf_document_id == PdfDocument.id)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
            .where(PdfDocumentSource.source_page_id.in_(url_ids))
            .distinct()
            .order_by(PdfDocument.id)
        ).all()
    )
    return [document_id for document_id in document_ids if _latest_pdf_snapshot(session, document_id)]


class ContentAggregationEvaluator:
    def __init__(
        self,
        *,
        sleep: Callable[[float], None] = time.sleep,
        session_factory: Callable[[], AbstractContextManager[Session]] = get_session,
        coordination_timeout_seconds: float = PROJECT_EVALUATION_COORDINATION_TIMEOUT_SECONDS,
        coordination_poll_seconds: float = PROJECT_EVALUATION_COORDINATION_POLL_SECONDS,
    ) -> None:
        self._sleep = sleep
        self._session_factory = session_factory
        self._coordination_timeout_seconds = coordination_timeout_seconds
        self._coordination_poll_seconds = coordination_poll_seconds

    def aggregate_pages(
        self,
        *,
        project_id: UUID,
        url_ids: list[UUID],
        client: LLMClient,
        pipeline_run_id: UUID | None = None,
        force: bool = False,
    ) -> list[PageAggregationSummary]:
        summaries: list[PageAggregationSummary] = []
        provider_unavailable = False
        for url_id in url_ids:
            prepared_or_summary = self._prepare_page_aggregation(
                project_id=project_id,
                url_id=url_id,
                client=client,
                pipeline_run_id=pipeline_run_id,
                force=force,
                provider_unavailable=provider_unavailable,
            )
            summary = (
                prepared_or_summary
                if isinstance(prepared_or_summary, PageAggregationSummary)
                else self._evaluate_prepared_page(prepared_or_summary, client=client)
            )
            summaries.append(summary)
            provider_unavailable = provider_unavailable or summary.provider_halted
        return summaries

    def _prepare_page_aggregation(
        self,
        *,
        project_id: UUID,
        url_id: UUID,
        client: LLMClient,
        pipeline_run_id: UUID | None,
        force: bool,
        provider_unavailable: bool = False,
    ) -> _PreparedPageAggregation | PageAggregationSummary:
        """Read inputs and persist the running state in one short transaction."""
        with self._session_factory() as session:
            ensure_default_llm_config(session)
            step = _get_step(session, PAGE_AGGREGATION_STEP_CODE)
            html_evaluation = _latest_current_html_evaluation(session, project_id, url_id)
            pdf_inputs = _linked_pdf_inputs(session, project_id, url_id)
            completed_pdf_inputs = [
                item
                for item in pdf_inputs
                if item.snapshot is not None
                and item.evaluation is not None
                and item.evaluation.status == "completed"
            ]
            unavailable_pdfs = _unavailable_pdf_inputs(pdf_inputs)
            input_completeness = _page_input_completeness(
                pdf_inputs=pdf_inputs,
                unavailable_pdfs=unavailable_pdfs,
            )
            input_hash = _input_hash(
                {
                    "html_evaluation_id": str(html_evaluation.id) if html_evaluation else None,
                    "html_status": html_evaluation.status if html_evaluation else "missing",
                    "pdf_evaluations": [
                        {
                            "snapshot_id": str(item.snapshot.id) if item.snapshot else None,
                            "evaluation_id": str(item.evaluation.id) if item.evaluation else None,
                            "status": item.evaluation.status if item.evaluation else "missing",
                        }
                        for item in pdf_inputs
                    ],
                    "provider": client.provider,
                    "model": client.model,
                    "prompt": step.prompt_template,
                    "force_nonce": (
                        str(pipeline_run_id) if force and pipeline_run_id else _now().isoformat()
                    )
                    if force
                    else None,
                }
            )
            existing = _find_page_aggregate(session, url_id, input_hash)
            if existing is not None and existing.status == "completed" and not force:
                return _page_summary(existing, reused=True, linked_pdf_count=len(pdf_inputs))

            evaluation = existing or PageContentEvaluationRun(
                project_id=project_id,
                url_id=url_id,
                pipeline_run_id=pipeline_run_id,
                html_evaluation_run_id=html_evaluation.id if html_evaluation else None,
                pdf_evaluation_run_ids=[
                    str(item.evaluation.id) for item in pdf_inputs if item.evaluation is not None
                ],
                input_hash=input_hash,
                status="pending",
                provider=client.provider,
                model=client.model,
                prompt_template=step.prompt_template,
                rendered_prompt=None,
                raw_response=None,
                result_payload={},
                final_score=None,
                summary=None,
                gaps=[],
                recommendations=[],
                error_message=None,
                started_at=_now(),
                finished_at=None,
            )
            if existing is None:
                session.add(evaluation)
            evaluation.pipeline_run_id = pipeline_run_id
            evaluation.started_at = _now()
            evaluation.finished_at = None
            evaluation.error_message = None
            evaluation.html_evaluation_run_id = html_evaluation.id if html_evaluation else None
            evaluation.pdf_evaluation_run_ids = [
                str(item.evaluation.id) for item in pdf_inputs if item.evaluation is not None
            ]

            html_waiting_reason = _html_waiting_reason(html_evaluation)
            if html_waiting_reason is not None:
                evaluation.status = "waiting_for_inputs"
                evaluation.result_payload = {
                    "waiting_reasons": [html_waiting_reason],
                    "input_completeness": input_completeness,
                }
                evaluation.error_message = html_waiting_reason
                session.flush()
                return _page_summary(
                    evaluation,
                    reused=False,
                    linked_pdf_count=len(pdf_inputs),
                    unavailable_pdf_count=len(unavailable_pdfs),
                )

            if provider_unavailable:
                evaluation.status = "waiting_for_inputs"
                evaluation.result_payload = {
                    "waiting_reasons": ["LLM provider unavailable; aggregation was not attempted"],
                    "input_completeness": input_completeness,
                }
                evaluation.error_message = "LLM provider unavailable; aggregation was not attempted"
                session.flush()
                return _page_summary(
                    evaluation,
                    reused=False,
                    linked_pdf_count=len(pdf_inputs),
                    unavailable_pdf_count=len(unavailable_pdfs),
                    provider_halted=True,
                )

            assert html_evaluation is not None
            payload = {
                "html_evaluation": json.dumps(_html_payload(html_evaluation), ensure_ascii=False),
                "pdf_evaluations": json.dumps(
                    [_pdf_payload(item) for item in completed_pdf_inputs], ensure_ascii=False
                ),
            }
            rendered = _render_prompt(step.prompt_template, payload)
            evaluation.status = "running"
            evaluation.provider = client.provider
            evaluation.model = client.model
            evaluation.prompt_template = step.prompt_template
            evaluation.rendered_prompt = rendered
            evaluation.raw_response = None
            evaluation.result_payload = {}
            evaluation.input_tokens = 0
            evaluation.output_tokens = 0
            evaluation.total_tokens = 0
            evaluation.estimated_cost = None
            evaluation.cost_currency = None
            session.flush()
            return _PreparedPageAggregation(
                evaluation_run_id=evaluation.id,
                rendered_prompt=rendered,
                linked_pdf_count=len(pdf_inputs),
                unavailable_pdf_count=len(unavailable_pdfs),
                expects_pdfs=bool(completed_pdf_inputs),
                input_completeness=input_completeness,
            )

    def _evaluate_prepared_page(
        self, prepared: _PreparedPageAggregation, *, client: LLMClient
    ) -> PageAggregationSummary:
        generation: LLMGeneration | None = None
        try:
            generation, retry_count = self._generate(client, prepared.rendered_prompt)
            parsed = _parse_page_aggregate(
                generation.text,
                expects_pdfs=prepared.expects_pdfs,
            )
            combined = parsed["combined_page_evaluation"]
            assert isinstance(combined, dict)
        except Exception as exc:
            return self._fail_page_aggregation(
                prepared,
                error=exc,
                generation=generation,
                retry_count=retry_count if generation is not None else 0,
            )
        return self._complete_page_aggregation(
            prepared,
            generation=generation,
            parsed=parsed,
            combined=combined,
            retry_count=retry_count,
        )

    def _complete_page_aggregation(
        self,
        prepared: _PreparedPageAggregation,
        *,
        generation: LLMGeneration,
        parsed: dict[str, object],
        combined: dict[str, object],
        retry_count: int,
    ) -> PageAggregationSummary:
        """Persist a successful provider response in its own short transaction."""
        with self._session_factory() as session:
            evaluation = _page_evaluation_or_raise(session, prepared.evaluation_run_id)
            evaluation.raw_response = generation.text
            parsed["input_completeness"] = prepared.input_completeness
            evaluation.result_payload = parsed
            evaluation.final_score = _score(combined.get("overall_score"))
            evaluation.summary = _optional_string(combined.get("summary"))
            evaluation.gaps = _strings(combined.get("html_gaps")) + _strings(
                combined.get("cross_content_issues")
            )
            evaluation.recommendations = _objects(combined.get("recommendations"))
            evaluation.status = "completed"
            evaluation.error_message = None
            _set_usage(evaluation, generation)
            evaluation.finished_at = _now()
            session.flush()
            return _page_summary(
                evaluation,
                reused=False,
                linked_pdf_count=prepared.linked_pdf_count,
                unavailable_pdf_count=prepared.unavailable_pdf_count,
                retry_count=retry_count,
            )

    def _fail_page_aggregation(
        self,
        prepared: _PreparedPageAggregation,
        *,
        error: Exception,
        generation: LLMGeneration | None,
        retry_count: int,
    ) -> PageAggregationSummary:
        """Persist an LLM or response-validation failure without affecting other pages."""
        with self._session_factory() as session:
            evaluation = _page_evaluation_or_raise(session, prepared.evaluation_run_id)
            evaluation.status = "failed"
            evaluation.error_message = str(error)
            if generation is not None:
                _set_usage(evaluation, generation)
            evaluation.finished_at = _now()
            session.flush()
            return _page_summary(
                evaluation,
                reused=False,
                linked_pdf_count=prepared.linked_pdf_count,
                unavailable_pdf_count=prepared.unavailable_pdf_count,
                retry_count=retry_count,
                provider_halted=should_halt_provider(error),
            )

    def aggregate_project(
        self,
        *,
        project_id: UUID,
        page_evaluation_run_ids: list[UUID],
        client: LLMClient,
        pipeline_run_id: UUID | None = None,
        force: bool = False,
    ) -> ProjectAggregationSummary:
        prepared_or_summary = self._prepare_project_aggregation(
            project_id=project_id,
            page_evaluation_run_ids=page_evaluation_run_ids,
            client=client,
            pipeline_run_id=pipeline_run_id,
            force=force,
        )
        while isinstance(prepared_or_summary, _ProjectEvaluationCoordination):
            waited = self._wait_for_project_evaluation(prepared_or_summary)
            if waited.status == "completed":
                return waited
            prepared_or_summary = self._prepare_project_aggregation(
                project_id=project_id,
                page_evaluation_run_ids=page_evaluation_run_ids,
                client=client,
                pipeline_run_id=pipeline_run_id,
                force=force,
            )
        if isinstance(prepared_or_summary, ProjectAggregationSummary):
            return prepared_or_summary
        prepared = prepared_or_summary

        return self._evaluate_prepared_project(prepared, client=client)

    def _prepare_project_aggregation(
        self,
        *,
        project_id: UUID,
        page_evaluation_run_ids: list[UUID],
        client: LLMClient,
        pipeline_run_id: UUID | None,
        force: bool,
    ) -> _PreparedProjectAggregation | ProjectAggregationSummary | _ProjectEvaluationCoordination:
        """Read project inputs and persist the running state in a short transaction."""
        with self._session_factory() as session:
            ensure_default_llm_config(session)
            step = _get_step(session, PROJECT_AGGREGATION_STEP_CODE)
            page_runs = _page_runs_by_ids(session, project_id, page_evaluation_run_ids)
            completed_page_runs = [run for run in page_runs if run.status == "completed"]
            unavailable_pages = _unavailable_page_inputs(
                requested_evaluation_ids=page_evaluation_run_ids,
                page_runs=page_runs,
            )
            input_completeness = _project_input_completeness(
                requested_page_count=len(page_evaluation_run_ids),
                unavailable_pages=unavailable_pages,
            )
            hash_payload = {
                "page_evaluations": [
                    {"id": str(run.id), "status": run.status} for run in completed_page_runs
                ],
                "unavailable_page_evaluations": unavailable_pages,
                "provider": client.provider,
                "model": client.model,
                "prompt": step.prompt_template,
            }
            cache_input_hash = _input_hash(hash_payload)
            existing = ProjectContentEvaluationRepository.find_by_project_and_input_hash(
                session, project_id, cache_input_hash
            )
            if existing is not None and existing.status == "completed" and not force:
                ProjectContentEvaluationRepository.record_usage(
                    session,
                    pipeline_run_id=pipeline_run_id,
                    evaluation_run_id=existing.id,
                    reused=True,
                )
                logger.info(
                    "project_content_evaluation_cache_hit",
                    extra={
                        "project_id": str(project_id),
                        "pipeline_run_id": str(pipeline_run_id) if pipeline_run_id else None,
                        "evaluation_run_id": str(existing.id),
                        "input_hash": cache_input_hash,
                    },
                )
                return _project_summary(existing, reused=True)
            if existing is not None and existing.status in {"pending", "running"}:
                return _ProjectEvaluationCoordination(
                    project_id=project_id,
                    input_hash=cache_input_hash,
                    pipeline_run_id=pipeline_run_id,
                )
            if existing is not None and existing.status == "failed":
                if not force and existing.automatic_retry_count >= MAX_AUTOMATIC_FAILED_CACHE_RETRIES:
                    ProjectContentEvaluationRepository.record_usage(
                        session,
                        pipeline_run_id=pipeline_run_id,
                        evaluation_run_id=existing.id,
                        reused=True,
                    )
                    return _project_summary(existing, reused=True)
                if not force:
                    existing.automatic_retry_count += 1
                evaluation = existing
            else:
                input_hash = (
                    _input_hash(
                        {**hash_payload, "force_nonce": str(pipeline_run_id or _now().isoformat())}
                    )
                    if force and existing is not None
                    else cache_input_hash
                )
                values: dict[str, object] = {
                    "project_id": project_id,
                    "pipeline_run_id": pipeline_run_id,
                    "page_evaluation_run_ids": [str(run.id) for run in completed_page_runs],
                    "input_hash": input_hash,
                    "status": "pending",
                    "provider": client.provider,
                    "model": client.model,
                    "prompt_template": step.prompt_template,
                    "rendered_prompt": None,
                    "raw_response": None,
                    "result_payload": {},
                    "final_score": None,
                    "summary": None,
                    "gaps": [],
                    "recommendations": [],
                    "error_message": None,
                    "started_at": _now(),
                    "finished_at": None,
                    "automatic_retry_count": 0,
                }
                evaluation, claimed = ProjectContentEvaluationRepository.claim(session, values)
                if not claimed:
                    if evaluation.status in {"pending", "running"}:
                        return _ProjectEvaluationCoordination(
                            project_id=project_id,
                            input_hash=input_hash,
                            pipeline_run_id=pipeline_run_id,
                        )
                    if evaluation.status == "completed":
                        ProjectContentEvaluationRepository.record_usage(
                            session,
                            pipeline_run_id=pipeline_run_id,
                            evaluation_run_id=evaluation.id,
                            reused=True,
                        )
                        return _project_summary(evaluation, reused=True)
                    if evaluation.status == "failed":
                        if not force and (
                            evaluation.automatic_retry_count
                            >= MAX_AUTOMATIC_FAILED_CACHE_RETRIES
                        ):
                            ProjectContentEvaluationRepository.record_usage(
                                session,
                                pipeline_run_id=pipeline_run_id,
                                evaluation_run_id=evaluation.id,
                                reused=True,
                            )
                            return _project_summary(evaluation, reused=True)
                        if not force:
                            evaluation.automatic_retry_count += 1
                ProjectContentEvaluationRepository.record_usage(
                    session,
                    pipeline_run_id=pipeline_run_id,
                    evaluation_run_id=evaluation.id,
                    reused=False,
                )

            evaluation.page_evaluation_run_ids = [str(run.id) for run in completed_page_runs]
            evaluation.started_at = _now()
            evaluation.finished_at = None
            evaluation.error_message = None

            if not completed_page_runs:
                message = "No completed page content evaluations are available"
                evaluation.status = "waiting_for_inputs"
                evaluation.final_score = None
                evaluation.summary = None
                evaluation.gaps = []
                evaluation.recommendations = []
                evaluation.result_payload = {
                    "input_completeness": input_completeness,
                    "summary_status": "no_completed_page_evaluations",
                }
                evaluation.error_message = message
                evaluation.finished_at = _now()
                session.flush()
                return _project_summary(evaluation, reused=False)

            project = session.get(Project, project_id)
            payload = {
                "project_metadata": json.dumps(
                    {
                        "project_id": str(project_id),
                        "name": project.name if project else None,
                        "domain": project.domain if project else None,
                        "page_count": len(completed_page_runs),
                    },
                    ensure_ascii=False,
                ),
                "page_evaluations": json.dumps(
                    [_page_payload(run) for run in completed_page_runs], ensure_ascii=False
                ),
            }
            rendered = _render_prompt(step.prompt_template, payload)
            evaluation.status = "running"
            evaluation.provider = client.provider
            evaluation.model = client.model
            evaluation.prompt_template = step.prompt_template
            evaluation.rendered_prompt = rendered
            evaluation.raw_response = None
            evaluation.result_payload = {}
            evaluation.input_tokens = 0
            evaluation.output_tokens = 0
            evaluation.total_tokens = 0
            evaluation.estimated_cost = None
            evaluation.cost_currency = None
            session.flush()
            return _PreparedProjectAggregation(
                evaluation_run_id=evaluation.id,
                rendered_prompt=rendered,
                input_completeness=input_completeness,
            )

    def _evaluate_prepared_project(
        self, prepared: _PreparedProjectAggregation, *, client: LLMClient
    ) -> ProjectAggregationSummary:
        generation: LLMGeneration | None = None
        try:
            generation, retry_count = self._generate(client, prepared.rendered_prompt)
            parsed = _parse_project_aggregate(generation.text)
        except Exception as exc:
            return self._fail_project_aggregation(
                prepared,
                error=exc,
                generation=generation,
                retry_count=retry_count if generation is not None else 0,
            )
        return self._complete_project_aggregation(
            prepared,
            generation=generation,
            parsed=parsed,
            retry_count=retry_count,
        )

    def _wait_for_project_evaluation(
        self, coordination: _ProjectEvaluationCoordination
    ) -> ProjectAggregationSummary:
        """Wait for a concurrent cache owner without holding a database transaction open."""
        deadline = time.monotonic() + self._coordination_timeout_seconds
        while True:
            with self._session_factory() as session:
                evaluation = ProjectContentEvaluationRepository.find_by_project_and_input_hash(
                    session, coordination.project_id, coordination.input_hash
                )
                if evaluation is None:
                    raise RuntimeError("Concurrent project content evaluation disappeared")
                if evaluation.status == "completed":
                    ProjectContentEvaluationRepository.record_usage(
                        session,
                        pipeline_run_id=coordination.pipeline_run_id,
                        evaluation_run_id=evaluation.id,
                        reused=True,
                    )
                    logger.info(
                        "project_content_evaluation_cache_hit",
                        extra={
                            "project_id": str(coordination.project_id),
                            "pipeline_run_id": (
                                str(coordination.pipeline_run_id)
                                if coordination.pipeline_run_id
                                else None
                            ),
                            "evaluation_run_id": str(evaluation.id),
                            "input_hash": coordination.input_hash,
                        },
                    )
                    return _project_summary(evaluation, reused=True)
                if evaluation.status == "failed":
                    return _project_summary(evaluation, reused=True)
            if time.monotonic() >= deadline:
                raise ProjectEvaluationCoordinationTimeout(
                    "Timed out waiting for a concurrent project content evaluation; retry later"
                )
            self._sleep(min(self._coordination_poll_seconds, max(0.0, deadline - time.monotonic())))

    def _complete_project_aggregation(
        self,
        prepared: _PreparedProjectAggregation,
        *,
        generation: LLMGeneration,
        parsed: dict[str, object],
        retry_count: int,
    ) -> ProjectAggregationSummary:
        """Persist a successful project response in its own short transaction."""
        with self._session_factory() as session:
            evaluation = _project_evaluation_or_raise(session, prepared.evaluation_run_id)
            evaluation.raw_response = generation.text
            parsed["input_completeness"] = prepared.input_completeness
            evaluation.result_payload = parsed
            evaluation.final_score = _score(parsed.get("overall_score"))
            evaluation.summary = _optional_string(parsed.get("summary"))
            evaluation.gaps = _strings(parsed.get("recurring_gaps"))
            evaluation.recommendations = _objects(parsed.get("prioritized_recommendations"))
            evaluation.status = "completed"
            evaluation.error_message = None
            _set_usage(evaluation, generation)
            evaluation.finished_at = _now()
            session.flush()
            return _project_summary(evaluation, reused=False, retry_count=retry_count)

    def _fail_project_aggregation(
        self,
        prepared: _PreparedProjectAggregation,
        *,
        error: Exception,
        generation: LLMGeneration | None,
        retry_count: int,
    ) -> ProjectAggregationSummary:
        """Persist an LLM or response-validation failure in its own transaction."""
        with self._session_factory() as session:
            evaluation = _project_evaluation_or_raise(session, prepared.evaluation_run_id)
            evaluation.status = "failed"
            evaluation.error_message = str(error)
            if generation is not None:
                _set_usage(evaluation, generation)
            evaluation.finished_at = _now()
            session.flush()
            return _project_summary(evaluation, reused=False, retry_count=retry_count)

    def _generate(self, client: LLMClient, prompt: str) -> tuple[LLMGeneration, int]:
        last_error: Exception | None = None
        for attempt in range(MAX_AGGREGATION_ATTEMPTS):
            try:
                generate_with_usage = getattr(client, "generate_with_usage", None)
                generation = (
                    generate_with_usage(prompt)
                    if callable(generate_with_usage)
                    else LLMGeneration(text=client.generate(prompt))
                )
                return generation, attempt
            except Exception as exc:
                last_error = exc
                if not is_retryable_provider_error(exc) or attempt == MAX_AGGREGATION_ATTEMPTS - 1:
                    raise
                self._sleep(RETRY_DELAYS_SECONDS[attempt])
        assert last_error is not None
        raise last_error


@dataclass(frozen=True)
class _PdfInput:
    document: PdfDocument
    snapshot: PdfContentSnapshot | None
    evaluation: PdfLlmEvaluationRun | None


def _linked_pdf_inputs(session: Session, project_id: UUID, url_id: UUID) -> list[_PdfInput]:
    documents = list(
        session.scalars(
            select(PdfDocument)
            .join(PdfDocumentSource, PdfDocumentSource.pdf_document_id == PdfDocument.id)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
            .where(PdfDocumentSource.source_page_id == url_id)
            .order_by(PdfDocument.pdf_url)
        ).all()
    )
    inputs: list[_PdfInput] = []
    for document in documents:
        snapshot = _latest_pdf_snapshot(session, document.id)
        if snapshot is None:
            inputs.append(_PdfInput(document=document, snapshot=None, evaluation=None))
            continue
        evaluation = session.scalar(
            select(PdfLlmEvaluationRun)
            .where(PdfLlmEvaluationRun.pdf_content_snapshot_id == snapshot.id)
            .order_by(PdfLlmEvaluationRun.started_at.desc(), PdfLlmEvaluationRun.created_at.desc())
            .limit(1)
        )
        inputs.append(_PdfInput(document=document, snapshot=snapshot, evaluation=evaluation))
    return inputs


def _latest_pdf_snapshot(session: Session, document_id: UUID) -> PdfContentSnapshot | None:
    return session.scalar(
        select(PdfContentSnapshot)
        .where(PdfContentSnapshot.pdf_document_id == document_id)
        .where(PdfContentSnapshot.extractor_version.like("%+normalize-v1"))
        .where(PdfContentSnapshot.is_complete.is_(True))
        .order_by(
            PdfContentSnapshot.fetched_at.desc().nullslast(),
            PdfContentSnapshot.created_at.desc(),
        )
        .limit(1)
    )


def _latest_current_html_evaluation(
    session: Session, project_id: UUID, url_id: UUID
) -> LLMPageEvaluationRun | None:
    snapshot = URLContentSnapshotRepository.find_latest_by_url_id(session=session, url_id=url_id)
    content = (snapshot.text_content if snapshot else None) or ""
    return session.scalar(
        select(LLMPageEvaluationRun)
        .where(LLMPageEvaluationRun.project_id == project_id)
        .where(LLMPageEvaluationRun.url_id == url_id)
        .where(LLMPageEvaluationRun.content_snapshot == content)
        .order_by(LLMPageEvaluationRun.started_at.desc(), LLMPageEvaluationRun.created_at.desc())
        .limit(1)
    )


def _html_waiting_reason(html_evaluation: LLMPageEvaluationRun | None) -> str | None:
    if html_evaluation is None:
        return "Current HTML evaluation is missing"
    if html_evaluation.status != "completed":
        return f"Current HTML evaluation is {html_evaluation.status}"
    return None


def _unavailable_pdf_inputs(pdf_inputs: list[_PdfInput]) -> list[dict[str, object]]:
    unavailable: list[dict[str, object]] = []
    for item in pdf_inputs:
        if item.snapshot is None:
            reason = "Normalized PDF snapshot is missing"
            status = getattr(item.document.status, "value", str(item.document.status))
        elif item.evaluation is None:
            reason = "PDF evaluation is missing"
            status = "pending"
        elif item.evaluation.status != "completed":
            reason = f"PDF evaluation is {item.evaluation.status}"
            status = item.evaluation.status
        else:
            continue
        unavailable.append(
            {
                "pdf_document_id": str(item.document.id),
                "url": item.document.pdf_url,
                "status": status,
                "reason": reason,
            }
        )
    return unavailable


def _page_input_completeness(
    *,
    pdf_inputs: list[_PdfInput],
    unavailable_pdfs: list[dict[str, object]],
) -> dict[str, object]:
    return {
        "linked_pdf_count": len(pdf_inputs),
        "included_pdf_count": len(pdf_inputs) - len(unavailable_pdfs),
        "unavailable_pdf_count": len(unavailable_pdfs),
        "unavailable_pdfs": unavailable_pdfs,
    }


def _unavailable_page_inputs(
    *,
    requested_evaluation_ids: list[UUID],
    page_runs: list[PageContentEvaluationRun],
) -> list[dict[str, object]]:
    page_runs_by_id = {page_run.id: page_run for page_run in page_runs}
    unavailable: list[dict[str, object]] = []
    for evaluation_id in requested_evaluation_ids:
        page_run = page_runs_by_id.get(evaluation_id)
        if page_run is None:
            unavailable.append(
                {
                    "evaluation_run_id": str(evaluation_id),
                    "status": "missing",
                    "reason": "Page-content evaluation record is missing",
                }
            )
        elif page_run.status != "completed":
            unavailable.append(
                {
                    "evaluation_run_id": str(page_run.id),
                    "url_id": str(page_run.url_id),
                    "status": page_run.status,
                    "reason": page_run.error_message
                    or f"Page-content evaluation is {page_run.status}",
                }
            )
    return unavailable


def _project_input_completeness(
    *,
    requested_page_count: int,
    unavailable_pages: list[dict[str, object]],
) -> dict[str, object]:
    return {
        "requested_page_count": requested_page_count,
        "included_page_count": requested_page_count - len(unavailable_pages),
        "unavailable_page_count": len(unavailable_pages),
        "unavailable_pages": unavailable_pages,
    }


def _html_payload(evaluation: LLMPageEvaluationRun) -> dict[str, object]:
    return {
        "evaluation_run_id": str(evaluation.id),
        "url": evaluation.page_url,
        "status": evaluation.status,
        "score": evaluation.final_score,
        "score_max": evaluation.final_score_max,
        "summary": evaluation.summary,
        "gaps": evaluation.gaps,
        "recommendations": evaluation.recommendations,
    }


def _pdf_payload(item: _PdfInput) -> dict[str, object]:
    assert item.evaluation is not None
    assert item.snapshot is not None
    return {
        "evaluation_run_id": str(item.evaluation.id),
        "pdf_document_id": str(item.document.id),
        "title": item.snapshot.title or item.snapshot.file_name,
        "url": item.snapshot.final_url or item.document.pdf_url,
        "status": item.evaluation.status,
        "score": item.evaluation.final_score,
        "summary": item.evaluation.executive_summary,
        "gaps": item.evaluation.gaps,
        "recommendations": item.evaluation.recommendations,
        "result": item.evaluation.result_payload,
    }


def _page_payload(evaluation: PageContentEvaluationRun) -> dict[str, object]:
    return {
        "evaluation_run_id": str(evaluation.id),
        "url_id": str(evaluation.url_id),
        "score": evaluation.final_score,
        "summary": evaluation.summary,
        "gaps": evaluation.gaps,
        "recommendations": evaluation.recommendations,
        "result": evaluation.result_payload,
    }


def _get_step(session: Session, code: str) -> LLMCriterionStep:
    step = session.scalar(
        select(LLMCriterionStep)
        .where(LLMCriterionStep.code == code)
        .where(LLMCriterionStep.is_active.is_(True))
        .limit(1)
    )
    if step is None:
        raise ValueError(f"Active content aggregation prompt is missing: {code}")
    return step


def _find_page_aggregate(
    session: Session, url_id: UUID, input_hash: str
) -> PageContentEvaluationRun | None:
    return session.scalar(
        select(PageContentEvaluationRun)
        .where(PageContentEvaluationRun.url_id == url_id)
        .where(PageContentEvaluationRun.input_hash == input_hash)
        .order_by(PageContentEvaluationRun.created_at.desc())
        .limit(1)
    )


def _page_evaluation_or_raise(session: Session, evaluation_run_id: UUID) -> PageContentEvaluationRun:
    evaluation = session.get(PageContentEvaluationRun, evaluation_run_id)
    if evaluation is None:
        raise RuntimeError(f"Page content evaluation run was not found: {evaluation_run_id}")
    return evaluation


def _project_evaluation_or_raise(
    session: Session, evaluation_run_id: UUID
) -> ProjectContentEvaluationRun:
    evaluation = session.get(ProjectContentEvaluationRun, evaluation_run_id)
    if evaluation is None:
        raise RuntimeError(f"Project content evaluation run was not found: {evaluation_run_id}")
    return evaluation


def _find_project_aggregate(
    session: Session, project_id: UUID, input_hash: str
) -> ProjectContentEvaluationRun | None:
    return session.scalar(
        select(ProjectContentEvaluationRun)
        .where(ProjectContentEvaluationRun.project_id == project_id)
        .where(ProjectContentEvaluationRun.input_hash == input_hash)
        .order_by(ProjectContentEvaluationRun.created_at.desc())
        .limit(1)
    )


def _page_runs_by_ids(
    session: Session, project_id: UUID, evaluation_ids: list[UUID]
) -> list[PageContentEvaluationRun]:
    if not evaluation_ids:
        return []
    rows = list(
        session.scalars(
            select(PageContentEvaluationRun)
            .where(PageContentEvaluationRun.project_id == project_id)
            .where(PageContentEvaluationRun.id.in_(evaluation_ids))
        ).all()
    )
    by_id = {row.id: row for row in rows}
    return [by_id[row_id] for row_id in evaluation_ids if row_id in by_id]


def _parse_page_aggregate(raw: str, *, expects_pdfs: bool) -> dict[str, object]:
    parsed = _parse_json(raw)
    combined = parsed.get("combined_page_evaluation")
    if not isinstance(combined, dict):
        raise ValueError("combined_page_evaluation must be an object")
    _score(combined.get("overall_score"))
    if not _optional_string(combined.get("summary")):
        raise ValueError("combined_page_evaluation.summary is required")
    pdf_overview = parsed.get("pdf_overview")
    if expects_pdfs:
        if not isinstance(pdf_overview, dict):
            raise ValueError("pdf_overview must be an object when PDFs are linked")
        _score(pdf_overview.get("overall_score"))
    elif pdf_overview is not None:
        raise ValueError("pdf_overview must be null when no PDFs are linked")
    return parsed


def _parse_project_aggregate(raw: str) -> dict[str, object]:
    parsed = _parse_json(raw)
    _score(parsed.get("overall_score"))
    if not _optional_string(parsed.get("summary")):
        raise ValueError("summary is required")
    return parsed


def _parse_json(raw: str) -> dict[str, object]:
    candidate = raw.strip()
    if candidate.startswith("```"):
        candidate = candidate.split("\n", 1)[1] if "\n" in candidate else ""
        if candidate.endswith("```"):
            candidate = candidate[:-3]
    parsed = json.loads(candidate.strip())
    if not isinstance(parsed, dict):
        raise ValueError("LLM response must be a JSON object")
    return parsed


def _score(value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("overall_score must be numeric")
    score = float(value)
    if not 0 <= score <= 100:
        raise ValueError("overall_score must be between 0 and 100")
    return score


def _input_hash(payload: dict[str, object]) -> str:
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode()).hexdigest()


def _render_prompt(template: str, values: Mapping[str, object]) -> str:
    rendered = template
    for key, value in values.items():
        rendered = rendered.replace("{{" + key + "}}", str(value))
    return rendered


def _set_usage(
    evaluation: PageContentEvaluationRun | ProjectContentEvaluationRun,
    generation: LLMGeneration,
) -> None:
    evaluation.input_tokens = generation.input_tokens
    evaluation.output_tokens = generation.output_tokens
    evaluation.total_tokens = generation.total_tokens
    evaluation.estimated_cost = generation.estimated_cost
    evaluation.cost_currency = generation.cost_currency


def _page_summary(
    evaluation: PageContentEvaluationRun,
    *,
    reused: bool,
    linked_pdf_count: int,
    unavailable_pdf_count: int | None = None,
    retry_count: int = 0,
    provider_halted: bool = False,
) -> PageAggregationSummary:
    if unavailable_pdf_count is None:
        unavailable_pdf_count = _safe_count(
            evaluation.result_payload,
            "input_completeness",
            "unavailable_pdf_count",
        )
    return PageAggregationSummary(
        evaluation_run_id=evaluation.id,
        url_id=evaluation.url_id,
        status=evaluation.status,
        reused=reused,
        linked_pdf_count=linked_pdf_count,
        unavailable_pdf_count=unavailable_pdf_count,
        input_tokens=0 if reused else evaluation.input_tokens,
        output_tokens=0 if reused else evaluation.output_tokens,
        total_tokens=0 if reused else evaluation.total_tokens,
        estimated_cost=None if reused else evaluation.estimated_cost,
        provider=evaluation.provider,
        model=evaluation.model,
        retry_count=retry_count,
        provider_halted=provider_halted,
    )


def _project_summary(
    evaluation: ProjectContentEvaluationRun, *, reused: bool, retry_count: int = 0
) -> ProjectAggregationSummary:
    unavailable_page_count = _safe_count(
        evaluation.result_payload,
        "input_completeness",
        "unavailable_page_count",
    )
    return ProjectAggregationSummary(
        evaluation_run_id=evaluation.id,
        status=evaluation.status,
        reused=reused,
        page_count=len(evaluation.page_evaluation_run_ids),
        unavailable_page_count=unavailable_page_count,
        input_tokens=0 if reused else evaluation.input_tokens,
        output_tokens=0 if reused else evaluation.output_tokens,
        total_tokens=0 if reused else evaluation.total_tokens,
        estimated_cost=None if reused else evaluation.estimated_cost,
        provider=evaluation.provider,
        model=evaluation.model,
        retry_count=retry_count,
    )


def _safe_count(payload: dict[str, object], nested_key: str, key: str) -> int:
    nested = payload.get(nested_key)
    if not isinstance(nested, dict):
        return 0
    value = nested.get(key)
    return int(value) if isinstance(value, int) and not isinstance(value, bool) else 0


def _optional_string(value: object) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def _strings(value: object) -> list[str]:
    return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []


def _objects(value: object) -> list[object]:
    return list(value) if isinstance(value, list) else []


def _now() -> datetime:
    return datetime.now(timezone.utc)
