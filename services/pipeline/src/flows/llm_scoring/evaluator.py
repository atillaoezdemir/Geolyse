from __future__ import annotations

import hashlib
import json
import logging
import time
from contextlib import AbstractContextManager
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from uuid import UUID

from sqlalchemy import and_, delete, or_, select
from sqlalchemy.orm import Session

from infra.db.session import get_session

from packages.core.db.models.LLMContentType import LLMContentType
from packages.core.db.models.LLMContentTypeCriterion import LLMContentTypeCriterion
from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMCriterionStep import LLMCriterionStep
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.models.LLMStepRun import LLMStepRun, LLMStepRunStatus
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from packages.core.db.repositories.URLContentSnapshotRepository import URLContentSnapshotRepository
from packages.core.llm_pipeline.config_service import ensure_default_llm_config
from packages.core.recommendations import sync_evaluation_recommendations

from .client import LLMClient, LLMGeneration, should_halt_provider
from .parsers import ParsedStepOutput, parse_step_output


logger = logging.getLogger(__name__)


CONTENT_TYPE_NAME_TO_CODE = {
    "studiengangsbeschreibung": "program_description",
    "bewerbung": "admissions",
    "kontakt & termine": "contact_dates",
    "faq": "faq",
    "beratung & zielgruppenangebote": "advising_target_support",
    "campus & leben": "campus_life",
    "aktuelles, meldungen & newsletter": "news_newsletter",
}


@dataclass(frozen=True)
class EvaluationSummary:
    evaluation_run_id: UUID
    url_id: UUID
    status: str
    final_score: float | None
    scored_criteria: int
    provider: str
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: Decimal | None
    provider_halted: bool


@dataclass(frozen=True)
class EvaluationUsage:
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: Decimal | None


@dataclass(frozen=True)
class _PreparedPageEvaluation:
    evaluation_run_id: UUID
    project_id: UUID
    url_id: UUID
    page_url: str
    content: str


@dataclass(frozen=True)
class _StepDefinition:
    id: UUID
    criterion_id: UUID | None
    code: str
    parser_code: str
    prompt_template: str
    depends_on_step_code: str | None


@dataclass(frozen=True)
class _CriterionPlan:
    id: UUID
    steps: list[_StepDefinition]


@dataclass(frozen=True)
class _PreparedStepRun:
    step_run_id: UUID
    rendered_prompt: str
    started_monotonic: float


def evaluate_project_pages(
    *,
    project_id: UUID,
    client: LLMClient,
    limit: int = 20,
    force: bool = False,
    url_ids: list[UUID] | None = None,
    pipeline_run_id: UUID | None = None,
    session_factory: Callable[[], AbstractContextManager[Session]] = get_session,
) -> list[EvaluationSummary]:
    return HtmlPageEvaluator(session_factory=session_factory).evaluate_project_pages(
        project_id=project_id,
        client=client,
        limit=limit,
        force=force,
        url_ids=url_ids,
        pipeline_run_id=pipeline_run_id,
    )


class HtmlPageEvaluator:
    """Evaluate HTML pages without keeping DB transactions open during provider calls."""

    def __init__(
        self,
        *,
        session_factory: Callable[[], AbstractContextManager[Session]] = get_session,
    ) -> None:
        self._session_factory = session_factory

    def evaluate_project_pages(
        self,
        *,
        project_id: UUID,
        client: LLMClient,
        limit: int = 20,
        force: bool = False,
        url_ids: list[UUID] | None = None,
        pipeline_run_id: UUID | None = None,
    ) -> list[EvaluationSummary]:
        page_ids = self.discover_page_ids(
            project_id=project_id,
            limit=limit,
            force=force,
            url_ids=url_ids,
            provider=client.provider,
            model=client.model,
        )

        summaries: list[EvaluationSummary] = []
        for page_id in page_ids:
            summary = self.evaluate_page(
                page_id=page_id,
                client=client,
                pipeline_run_id=pipeline_run_id,
            )
            summaries.append(summary)
            if summary.provider_halted:
                logger.warning(
                    "html_llm_batch_halted",
                    extra={
                        "project_id": str(project_id),
                        "url_id": str(page_id),
                        "remaining_page_count": len(page_ids) - len(summaries),
                    },
                )
                break
        return summaries

    def discover_page_ids(
        self,
        *,
        project_id: UUID,
        limit: int = 20,
        force: bool = False,
        url_ids: list[UUID] | None = None,
        provider: str = "gemini",
        model: str | None = None,
    ) -> list[UUID]:
        with self._session_factory() as session:
            ensure_default_llm_config(session)
            config_hash = _evaluation_config_hash(session, provider=provider, model=model)
            return _find_pages_to_evaluate(
                session=session,
                project_id=project_id,
                limit=limit,
                force=force,
                url_ids=url_ids,
                evaluation_config_hash=config_hash,
                provider=provider,
                model=model,
            )

    def evaluate_page(
        self,
        *,
        page_id: UUID,
        client: LLMClient,
        pipeline_run_id: UUID | None,
    ) -> EvaluationSummary:
        page = self._prepare_page_evaluation(
            page_id=page_id,
            client=client,
            pipeline_run_id=pipeline_run_id,
        )
        step_raw_outputs: dict[str, str] = {}
        failed_steps = 0
        gaps: list[str] = []
        recommendations: list[str] = []
        summaries: list[str] = []

        detect_step = self._detect_step_definition()
        detect_result = self._run_step(
            page=page,
            content_type_id=None,
            criterion_id=None,
            step=detect_step,
            input_payload={"content": page.content},
            client=client,
            pipeline_run_id=pipeline_run_id,
        )
        step_raw_outputs[detect_step.code] = detect_result.raw_response
        if detect_result.parsed.parse_status != "parsed":
            failed_steps += 1

        content_type_id, criteria = self._resolve_criteria_plan(
            evaluation_run_id=page.evaluation_run_id,
            parsed_output=detect_result.parsed.parsed_output,
        )
        provider_halted = detect_result.provider_halted
        scored_criteria = 0

        for criterion in criteria:
            if provider_halted:
                break
            latest_scoring_output: ParsedStepOutput | None = None
            parent_step_run_id: UUID | None = None
            for step in criterion.steps:
                input_payload = _build_input_payload(
                    content=page.content,
                    step=step,
                    step_raw_outputs=step_raw_outputs,
                )
                run_result = self._run_step(
                    page=page,
                    content_type_id=content_type_id,
                    criterion_id=criterion.id,
                    step=step,
                    input_payload=input_payload,
                    client=client,
                    parent_step_run_id=parent_step_run_id,
                    pipeline_run_id=pipeline_run_id,
                )
                parent_step_run_id = run_result.step_run_id
                step_raw_outputs[step.code] = run_result.raw_response
                if run_result.parsed.parse_status != "parsed":
                    failed_steps += 1
                if run_result.parsed.score is not None:
                    latest_scoring_output = run_result.parsed
                if run_result.parsed.gaps:
                    gaps.extend(run_result.parsed.gaps)
                if run_result.parsed.recommendations:
                    recommendations.extend(run_result.parsed.recommendations)
                if run_result.parsed.summary:
                    summaries.append(run_result.parsed.summary)
                if run_result.provider_halted:
                    provider_halted = True
                    break
            if latest_scoring_output:
                scored_criteria += 1

        return self._finalize_page_evaluation(
            page=page,
            client=client,
            scored_criteria=scored_criteria,
            failed_steps=failed_steps,
            gaps=gaps,
            recommendations=recommendations,
            summaries=summaries,
            provider_halted=provider_halted,
        )

    def _prepare_page_evaluation(
        self,
        *,
        page_id: UUID,
        client: LLMClient,
        pipeline_run_id: UUID | None,
    ) -> _PreparedPageEvaluation:
        """Persist a page run before the first provider request."""
        with self._session_factory() as session:
            page = session.get(URL, page_id)
            if page is None:
                raise ValueError(f"URL does not exist: {page_id}")
            snapshot = URLContentSnapshotRepository.find_latest_by_url_id(
                session=session,
                url_id=page.id,
            )
            source_content = (snapshot.text_content if snapshot and snapshot.text_content else "").strip()
            # `content_preview` is only a UI/report convenience. The evaluator must use the
            # complete immutable snapshot so fetched content is not silently truncated for LLMs.
            if not source_content:
                raise ValueError(f"URL has no extracted content: {page.id}")
            config_hash = _evaluation_config_hash(
                session, provider=client.provider, model=client.model
            )

            evaluation = LLMPageEvaluationRun(
                project_id=page.project_id,
                pipeline_run_id=pipeline_run_id,
                url_id=page.id,
                content_type_id=None,
                page_url=page.url,
                content_snapshot=source_content,
                evaluation_config_hash=config_hash,
                status=LLMStepRunStatus.RUNNING,
                provider=client.provider,
                model=client.model,
                trigger_source="pipeline" if pipeline_run_id else "manual",
                final_score=None,
                final_score_max=None,
                summary=None,
                gaps=[],
                recommendations=[],
                error_message=None,
                started_at=datetime.now(),
                finished_at=None,
            )
            session.add(evaluation)
            session.flush()
            return _PreparedPageEvaluation(
                evaluation_run_id=evaluation.id,
                project_id=page.project_id,
                url_id=page.id,
                page_url=page.url,
                content=source_content,
            )

    def _detect_step_definition(self) -> _StepDefinition:
        with self._session_factory() as session:
            return _step_definition(_get_step(session, "detectContentType"))

    def _resolve_criteria_plan(
        self,
        *,
        evaluation_run_id: UUID,
        parsed_output: dict[str, object],
    ) -> tuple[UUID | None, list[_CriterionPlan]]:
        with self._session_factory() as session:
            content_type = _resolve_content_type(session, parsed_output)
            if content_type is None:
                content_type = _get_content_type_by_code(session, "program_description")
            evaluation = session.get(LLMPageEvaluationRun, evaluation_run_id)
            if evaluation is None:
                raise ValueError(f"Page evaluation does not exist: {evaluation_run_id}")
            content_type_id = content_type.id if content_type else None
            evaluation.content_type_id = content_type_id
            criteria = _criteria_for_content_type(session, content_type_id)
            return content_type_id, [
                _CriterionPlan(
                    id=criterion.id,
                    steps=[
                        _step_definition(step)
                        for step in _steps_for_criterion(session, criterion.id)
                    ],
                )
                for criterion in criteria
            ]

    def _run_step(
        self,
        *,
        page: _PreparedPageEvaluation,
        content_type_id: UUID | None,
        criterion_id: UUID | None,
        step: _StepDefinition,
        input_payload: dict[str, object],
        client: LLMClient,
        parent_step_run_id: UUID | None = None,
        pipeline_run_id: UUID | None = None,
    ) -> StepRunResult:
        prepared = self._prepare_step_run(
            page=page,
            content_type_id=content_type_id,
            criterion_id=criterion_id,
            step=step,
            input_payload=input_payload,
            client=client,
            parent_step_run_id=parent_step_run_id,
            pipeline_run_id=pipeline_run_id,
        )

        raw_response = ""
        provider_halted = False
        try:
            generation = _generate_with_usage(client=client, prompt=prepared.rendered_prompt)
            raw_response = generation.text
            parsed = parse_step_output(step.parser_code, raw_response)
            status = (
                LLMStepRunStatus.COMPLETED
                if parsed.parse_status == "parsed"
                else LLMStepRunStatus.PARSE_FAILED
            )
            error_message = None
        except Exception as exc:
            parsed = ParsedStepOutput(
                parsed_output={"error": str(exc)},
                parse_status="failed",
                gaps=[str(exc)],
            )
            generation = None
            status = LLMStepRunStatus.FAILED
            error_message = str(exc)
            provider_halted = should_halt_provider(exc)
            logger.warning(
                "html_llm_step_failed",
                extra={
                    "evaluation_run_id": str(page.evaluation_run_id),
                    "url_id": str(page.url_id),
                    "step_code": step.code,
                    "error_type": type(exc).__name__,
                    "error_message": str(exc)[:500],
                    "provider_halted": provider_halted,
                },
            )

        self._persist_step_result(
            prepared=prepared,
            page=page,
            step=step,
            raw_response=raw_response,
            parsed=parsed,
            status=status,
            error_message=error_message,
            generation=generation,
        )
        return StepRunResult(
            step_run_id=prepared.step_run_id,
            parsed=parsed,
            raw_response=raw_response,
            provider_halted=provider_halted,
        )

    def _prepare_step_run(
        self,
        *,
        page: _PreparedPageEvaluation,
        content_type_id: UUID | None,
        criterion_id: UUID | None,
        step: _StepDefinition,
        input_payload: dict[str, object],
        client: LLMClient,
        parent_step_run_id: UUID | None,
        pipeline_run_id: UUID | None,
    ) -> _PreparedStepRun:
        rendered_prompt = _render_prompt(step.prompt_template, input_payload)
        with self._session_factory() as session:
            step_run = LLMStepRun(
                page_evaluation_run_id=page.evaluation_run_id,
                project_id=page.project_id,
                pipeline_run_id=pipeline_run_id,
                url_id=page.url_id,
                content_type_id=content_type_id,
                criterion_id=criterion_id,
                step_id=step.id,
                parent_step_run_id=parent_step_run_id,
                page_url=page.page_url,
                step_code=step.code,
                status=LLMStepRunStatus.RUNNING,
                provider=client.provider,
                model=client.model,
                input_payload=input_payload,
                prompt_template=step.prompt_template,
                rendered_prompt=rendered_prompt,
                error_message=None,
                started_at=datetime.now(),
                finished_at=None,
            )
            session.add(step_run)
            session.flush()
            step_run_id = step_run.id

        logger.info(
            "html_llm_step_started",
            extra={
                "evaluation_run_id": str(page.evaluation_run_id),
                "url_id": str(page.url_id),
                "step_code": step.code,
                "provider": client.provider,
                "model": client.model,
            },
        )
        return _PreparedStepRun(
            step_run_id=step_run_id,
            rendered_prompt=rendered_prompt,
            started_monotonic=time.monotonic(),
        )

    def _persist_step_result(
        self,
        *,
        prepared: _PreparedStepRun,
        page: _PreparedPageEvaluation,
        step: _StepDefinition,
        raw_response: str,
        parsed: ParsedStepOutput,
        status: LLMStepRunStatus,
        error_message: str | None,
        generation: LLMGeneration | None,
    ) -> None:
        with self._session_factory() as session:
            step_run = session.get(LLMStepRun, prepared.step_run_id)
            if step_run is None:
                raise ValueError(f"LLM step run does not exist: {prepared.step_run_id}")
            if generation is not None:
                step_run.input_tokens = generation.input_tokens
                step_run.output_tokens = generation.output_tokens
                step_run.total_tokens = generation.total_tokens
                step_run.estimated_cost = generation.estimated_cost
                step_run.cost_currency = generation.cost_currency
            step_run.status = status
            step_run.error_message = error_message
            step_run.finished_at = datetime.now()
            session.add(
                LLMStepResult(
                    step_run_id=step_run.id,
                    raw_response=raw_response,
                    parsed_output=parsed.parsed_output,
                    parse_status=parsed.parse_status,
                    score=parsed.score,
                    score_max=parsed.score_max,
                    summary=parsed.summary,
                    gaps=parsed.gaps or [],
                    recommendations=parsed.recommendations or [],
                )
            )
            session.flush()

        logger.info(
            "html_llm_step_finished",
            extra={
                "evaluation_run_id": str(page.evaluation_run_id),
                "url_id": str(page.url_id),
                "step_code": step.code,
                "status": str(status),
                "duration_seconds": round(time.monotonic() - prepared.started_monotonic, 3),
                "input_tokens": generation.input_tokens if generation else 0,
                "output_tokens": generation.output_tokens if generation else 0,
            },
        )

    def _finalize_page_evaluation(
        self,
        *,
        page: _PreparedPageEvaluation,
        client: LLMClient,
        scored_criteria: int,
        failed_steps: int,
        gaps: list[str],
        recommendations: list[str],
        summaries: list[str],
        provider_halted: bool,
    ) -> EvaluationSummary:
        with self._session_factory() as session:
            evaluation = session.get(LLMPageEvaluationRun, page.evaluation_run_id)
            if evaluation is None:
                raise ValueError(f"Page evaluation does not exist: {page.evaluation_run_id}")
            # Criteria are independent measurements. No empirically justified aggregate exists.
            evaluation.final_score = None
            evaluation.final_score_max = None
            evaluation.status = "failed" if scored_criteria == 0 else (
                "completed" if failed_steps == 0 else "partial"
            )
            evaluation.summary = _join_unique(summaries[:3]) or None
            evaluation.gaps = _unique(gaps)
            evaluation.recommendations = _unique(recommendations)
            evaluation.finished_at = datetime.now()
            session.flush()
            sync_evaluation_recommendations(session=session, evaluation=evaluation)
            _discard_superseded_failed_evaluations(session=session, evaluation=evaluation)
            usage = _evaluation_usage(session=session, evaluation_id=evaluation.id)
            return EvaluationSummary(
                evaluation_run_id=evaluation.id,
                url_id=page.url_id,
                status=evaluation.status,
                final_score=evaluation.final_score,
                scored_criteria=scored_criteria,
                provider=client.provider,
                model=client.model,
                input_tokens=usage.input_tokens,
                output_tokens=usage.output_tokens,
                total_tokens=usage.total_tokens,
                estimated_cost=usage.estimated_cost,
                provider_halted=provider_halted,
            )


def _discard_superseded_failed_evaluations(
    session: Session,
    evaluation: LLMPageEvaluationRun,
) -> None:
    """Drop a page's earlier failed evaluations once a newer run exists.

    Provider outages leave behind runs that hold no scores, no summary and no usable steps, and
    they pile up on every retry. The run that just finished is always kept, so the page keeps
    reporting exactly what it reported before, including a failed newest attempt.
    """
    superseded = (
        select(LLMPageEvaluationRun.id)
        .where(LLMPageEvaluationRun.url_id == evaluation.url_id)
        .where(LLMPageEvaluationRun.project_id == evaluation.project_id)
        .where(LLMPageEvaluationRun.status == "failed")
        .where(LLMPageEvaluationRun.id != evaluation.id)
    )
    ids = list(session.scalars(superseded).all())
    if not ids:
        return

    session.execute(delete(LLMPageEvaluationRun).where(LLMPageEvaluationRun.id.in_(ids)))
    logger.info(
        "html_llm_failed_evaluations_discarded",
        extra={"url_id": str(evaluation.url_id), "discarded_count": len(ids)},
    )


@dataclass(frozen=True)
class StepRunResult:
    step_run_id: UUID
    parsed: ParsedStepOutput
    raw_response: str
    provider_halted: bool = False


def _generate_with_usage(client: LLMClient, prompt: str) -> LLMGeneration:
    generate_with_usage = getattr(client, "generate_with_usage", None)
    if callable(generate_with_usage):
        return generate_with_usage(prompt)
    return LLMGeneration(text=client.generate(prompt))


def _evaluation_usage(session: Session, evaluation_id: UUID) -> EvaluationUsage:
    step_runs = list(
        session.scalars(
            select(LLMStepRun).where(LLMStepRun.page_evaluation_run_id == evaluation_id)
        ).all()
    )
    costs = [step_run.estimated_cost for step_run in step_runs if step_run.estimated_cost]
    return EvaluationUsage(
        input_tokens=sum(step_run.input_tokens for step_run in step_runs),
        output_tokens=sum(step_run.output_tokens for step_run in step_runs),
        total_tokens=sum(step_run.total_tokens for step_run in step_runs),
        estimated_cost=sum(costs, Decimal("0")) if costs else None,
    )


def _find_pages_to_evaluate(
    session: Session,
    project_id: UUID,
    limit: int,
    force: bool,
    url_ids: list[UUID] | None,
    evaluation_config_hash: str,
    provider: str,
    model: str | None,
) -> list[UUID]:
    if url_ids == []:
        return []
    stmt = (
        select(URL)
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
        .limit(max(1, min(limit, 100)))
    )
    if url_ids is not None:
        stmt = stmt.where(URL.id.in_(url_ids))
    if not force:
        latest_status = (
            select(LLMPageEvaluationRun.status)
            .where(LLMPageEvaluationRun.project_id == project_id)
            .where(LLMPageEvaluationRun.url_id == URL.id)
            .order_by(
                LLMPageEvaluationRun.started_at.desc(),
                LLMPageEvaluationRun.created_at.desc(),
            )
            .limit(1)
            .scalar_subquery()
        )
        latest_content_snapshot = (
            select(LLMPageEvaluationRun.content_snapshot)
            .where(LLMPageEvaluationRun.project_id == project_id)
            .where(LLMPageEvaluationRun.url_id == URL.id)
            .order_by(
                LLMPageEvaluationRun.started_at.desc(),
                LLMPageEvaluationRun.created_at.desc(),
            )
            .limit(1)
            .scalar_subquery()
        )
        latest_config_hash = (
            select(LLMPageEvaluationRun.evaluation_config_hash)
            .where(LLMPageEvaluationRun.project_id == project_id)
            .where(LLMPageEvaluationRun.url_id == URL.id)
            .order_by(
                LLMPageEvaluationRun.started_at.desc(),
                LLMPageEvaluationRun.created_at.desc(),
            )
            .limit(1)
            .scalar_subquery()
        )
        latest_provider = (
            select(LLMPageEvaluationRun.provider)
            .where(LLMPageEvaluationRun.project_id == project_id)
            .where(LLMPageEvaluationRun.url_id == URL.id)
            .order_by(
                LLMPageEvaluationRun.started_at.desc(),
                LLMPageEvaluationRun.created_at.desc(),
            )
            .limit(1)
            .scalar_subquery()
        )
        latest_model = (
            select(LLMPageEvaluationRun.model)
            .where(LLMPageEvaluationRun.project_id == project_id)
            .where(LLMPageEvaluationRun.url_id == URL.id)
            .order_by(
                LLMPageEvaluationRun.started_at.desc(),
                LLMPageEvaluationRun.created_at.desc(),
            )
            .limit(1)
            .scalar_subquery()
        )
        current_content_preview = (
            select(URLContentSnapshot.text_content)
            .where(URLContentSnapshot.url_id == URL.id)
            .order_by(
                URLContentSnapshot.fetched_at.desc().nullslast(),
                URLContentSnapshot.created_at.desc(),
            )
            .limit(1)
            .scalar_subquery()
        )
        stmt = stmt.where(
            or_(
                latest_status.is_(None),
                latest_status == "failed",
                and_(
                    latest_status.in_(["completed", "partial"]),
                    or_(
                        latest_content_snapshot != current_content_preview,
                        latest_config_hash.is_distinct_from(evaluation_config_hash),
                        latest_provider.is_distinct_from(provider),
                        latest_model.is_distinct_from(model),
                    ),
                ),
            )
        )
    return list(session.scalars(stmt.with_only_columns(URL.id)).all())


def _evaluation_config_hash(session: Session, *, provider: str, model: str | None) -> str:
    active_steps = list(
        session.execute(
            select(
                LLMCriterionStep.code,
                LLMCriterionStep.prompt_template,
                LLMCriterionStep.parser_code,
                LLMCriterionStep.depends_on_step_code,
            )
            .where(LLMCriterionStep.is_active.is_(True))
            .order_by(LLMCriterionStep.code)
        )
    )
    payload = {
        "provider": provider,
        "model": model,
        "steps": [list(row) for row in active_steps],
    }
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode()).hexdigest()


def _get_step(session: Session, code: str) -> LLMCriterionStep:
    step = session.scalar(
        select(LLMCriterionStep)
        .where(LLMCriterionStep.code == code)
        .where(LLMCriterionStep.is_active.is_(True))
        .limit(1)
    )
    if step is None:
        raise ValueError(f"LLM step is not configured: {code}")
    return step


def _get_content_type_by_code(session: Session, code: str) -> LLMContentType | None:
    return session.scalar(select(LLMContentType).where(LLMContentType.code == code).limit(1))


def _resolve_content_type(
    session: Session,
    parsed_output: dict[str, object],
) -> LLMContentType | None:
    raw_content_type = str(parsed_output.get("content_type") or "").strip().lower()
    for name, code in CONTENT_TYPE_NAME_TO_CODE.items():
        if raw_content_type.startswith(name):
            return _get_content_type_by_code(session, code)
    return _get_content_type_by_code(session, raw_content_type)


def _criteria_for_content_type(
    session: Session, content_type_id: UUID | None
) -> list[LLMCriterion]:
    if content_type_id is None:
        return []
    return list(
        session.scalars(
            select(LLMCriterion)
            .join(LLMContentTypeCriterion, LLMContentTypeCriterion.criterion_id == LLMCriterion.id)
            .where(LLMContentTypeCriterion.content_type_id == content_type_id)
            .where(LLMContentTypeCriterion.is_enabled.is_(True))
            .where(LLMCriterion.is_active.is_(True))
            .order_by(LLMContentTypeCriterion.sort_order, LLMCriterion.sort_order)
        ).all()
    )


def _steps_for_criterion(session: Session, criterion_id: UUID) -> list[LLMCriterionStep]:
    return list(
        session.scalars(
            select(LLMCriterionStep)
            .where(LLMCriterionStep.criterion_id == criterion_id)
            .where(LLMCriterionStep.is_active.is_(True))
            .order_by(LLMCriterionStep.sort_order)
        ).all()
    )


def _step_definition(step: LLMCriterionStep) -> _StepDefinition:
    return _StepDefinition(
        id=step.id,
        criterion_id=step.criterion_id,
        code=step.code,
        parser_code=step.parser_code,
        prompt_template=step.prompt_template,
        depends_on_step_code=step.depends_on_step_code,
    )


def _build_input_payload(
    content: str,
    step: _StepDefinition,
    step_raw_outputs: dict[str, str],
) -> dict[str, object]:
    payload: dict[str, object] = {"content": content}
    if step.depends_on_step_code:
        raw_dependency = step_raw_outputs.get(step.depends_on_step_code, "")
        if step.code == "scoreCoverage":
            payload["generated_questions"] = raw_dependency
        elif step.code == "scoreUniqueness":
            payload["detected_candidates"] = raw_dependency
        elif step.code == "scoreRelationshipDepth":
            payload["extracted_relationships"] = raw_dependency
        elif step.code == "scoreAuthoritySignals":
            payload["extracted_evidence"] = raw_dependency
    return payload


def _render_prompt(template: str, values: dict[str, object]) -> str:
    rendered = template
    for key, value in values.items():
        rendered = rendered.replace("{{" + key + "}}", str(value))
    return rendered


def _unique(values: list[str]) -> list[str]:
    seen = set()
    result = []
    for value in values:
        clean = value.strip()
        if clean and clean not in seen:
            result.append(clean)
            seen.add(clean)
    return result


def _join_unique(values: list[str]) -> str:
    return " | ".join(_unique(values))
