from __future__ import annotations

import hashlib
import json
import os
import time
from contextlib import AbstractContextManager
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Any, Callable
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from infra.db.session import get_session

from packages.core.db.models.LLMCriterionStep import LLMCriterionStep
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfDocument import PdfDocument
from packages.core.db.models.PdfLlmChunk import PdfLlmChunk
from packages.core.db.models.PdfLlmChunkRun import PdfLlmChunkRun
from packages.core.db.models.PdfLlmEvaluationRun import PdfLlmEvaluationRun
from packages.core.db.repositories.PdfContentSnapshotPageRepository import PdfContentSnapshotPageRepository
from packages.core.llm_pipeline.config_service import ensure_default_llm_config

from .client import (
    LLMClient,
    LLMGeneration,
    is_retryable_provider_error,
    should_halt_provider,
)


PDF_CHUNK_STEP_CODE = "pdfChunkGeoEvaluation"
PDF_AGGREGATION_STEP_CODE = "pdfDocumentAggregation"
DEFAULT_PAGES_PER_CHUNK = 5
MAX_CHUNK_INPUT_TOKENS = 16_000
MAX_LLM_ATTEMPTS = 3
RETRY_DELAYS_SECONDS = (2.0, 10.0)


@dataclass(frozen=True)
class PdfEvaluationSummary:
    evaluation_run_id: UUID
    pdf_document_id: UUID
    snapshot_id: UUID
    status: str
    chunk_count: int
    processed_chunk_count: int
    reused_chunk_count: int
    retried_chunk_count: int
    retry_count: int
    failed_chunk_count: int
    aggregate_status: str
    final_score: int | None
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: Decimal | None
    reused_evaluation: bool
    provider_halted: bool


@dataclass(frozen=True)
class _PreparedEvaluation:
    """Detached PDF inputs collected before provider calls begin."""

    evaluation_id: UUID
    document: PdfDocument
    snapshot: PdfContentSnapshot
    chunks: list[PdfLlmChunk]
    chunk_prompt_template: str
    aggregation_prompt_template: str
    pending_chunks: list[tuple[PdfLlmChunk, bool]]
    reused_chunk_count: int


class PdfLlmEvaluator:
    """Persists and evaluates normalized PDF content without touching the HTML evaluator."""

    def __init__(
        self,
        *,
        sleep: Callable[[float], None] = time.sleep,
        request_delay_seconds: float | None = None,
        session_factory: Callable[[], AbstractContextManager[Session]] = get_session,
    ) -> None:
        self._sleep = sleep
        self._request_delay_seconds = (
            request_delay_seconds
            if request_delay_seconds is not None
            else float(os.getenv("PDF_LLM_REQUEST_DELAY_SECONDS", "2"))
        )
        self._session_factory = session_factory

    def evaluate_document(
        self,
        *,
        project_id: UUID,
        pdf_document_id: UUID,
        client: LLMClient,
        pipeline_run_id: UUID | None = None,
        force: bool = False,
        pages_per_chunk: int = DEFAULT_PAGES_PER_CHUNK,
    ) -> PdfEvaluationSummary:
        prepared_or_summary = self._prepare_evaluation(
            project_id=project_id,
            pdf_document_id=pdf_document_id,
            client=client,
            pipeline_run_id=pipeline_run_id,
            force=force,
            pages_per_chunk=pages_per_chunk,
        )
        if isinstance(prepared_or_summary, PdfEvaluationSummary):
            return prepared_or_summary
        prepared = prepared_or_summary

        retried_chunk_count = 0
        provider_halted = False
        for index, (chunk, had_prior_run) in enumerate(prepared.pending_chunks):
            payload = self._chunk_payload(
                document=prepared.document,
                snapshot=prepared.snapshot,
                chunk=chunk,
            )
            result, chunk_provider_halted = self._run_chunk(
                evaluation_id=prepared.evaluation_id,
                chunk=chunk,
                prompt_template=prepared.chunk_prompt_template,
                payload=payload,
                client=client,
            )
            provider_halted = provider_halted or chunk_provider_halted
            if result is None:
                retried_chunk_count += 1
            elif had_prior_run:
                retried_chunk_count += 1
            if provider_halted:
                break
            if index < len(prepared.pending_chunks) - 1 and self._request_delay_seconds > 0:
                self._sleep(self._request_delay_seconds)

        completed_results, failed_page_ranges, aggregation_status = self._chunk_progress(
            evaluation_id=prepared.evaluation_id,
            chunks=prepared.chunks,
        )
        if not failed_page_ranges and completed_results and aggregation_status != "completed":
            aggregate_payload = self._aggregate_payload(
                document=prepared.document,
                snapshot=prepared.snapshot,
                chunks=prepared.chunks,
                results=completed_results,
                failed_page_ranges=[],
            )
            _, aggregate_provider_halted = self._run_aggregate(
                evaluation_id=prepared.evaluation_id,
                prompt_template=prepared.aggregation_prompt_template,
                payload=aggregate_payload,
                client=client,
            )
            provider_halted = provider_halted or aggregate_provider_halted

        return self._finalize_evaluation(
            evaluation_id=prepared.evaluation_id,
            chunks=prepared.chunks,
            reused_chunk_count=prepared.reused_chunk_count,
            retried_chunk_count=retried_chunk_count,
            provider_halted=provider_halted,
        )

    def _prepare_evaluation(
        self,
        *,
        project_id: UUID,
        pdf_document_id: UUID,
        client: LLMClient,
        pipeline_run_id: UUID | None,
        force: bool,
        pages_per_chunk: int,
    ) -> _PreparedEvaluation | PdfEvaluationSummary:
        """Do all initial reads and writes in one short DB transaction."""
        with self._session_factory() as session:
            ensure_default_llm_config(session)
            document = session.scalar(
                select(PdfDocument)
                .where(PdfDocument.id == pdf_document_id)
                .where(PdfDocument.project_id == project_id)
                .where(PdfDocument.is_within_project_limit.is_(True))
                .limit(1)
            )
            if document is None:
                raise ValueError(f"PDF document was not found for project: {pdf_document_id}")

            snapshot = self._find_latest_normalized_snapshot(session, document.id)
            if snapshot is None:
                raise ValueError(f"PDF document has no normalized Markdown snapshot: {pdf_document_id}")
            pages = PdfContentSnapshotPageRepository.find_by_snapshot_id(session, snapshot.id)
            if not pages:
                raise ValueError(f"PDF snapshot has no page-level content: {snapshot.id}")

            chunk_step = self._get_step(session, PDF_CHUNK_STEP_CODE)
            aggregation_step = self._get_step(session, PDF_AGGREGATION_STEP_CODE)
            evaluation: PdfLlmEvaluationRun | None = None
            if not force:
                evaluation = self._find_matching_evaluation(
                    session=session,
                    snapshot_id=snapshot.id,
                    provider=client.provider,
                    model=client.model,
                    chunk_prompt_template=chunk_step.prompt_template,
                    aggregation_prompt_template=aggregation_step.prompt_template,
                )
                if evaluation is not None and evaluation.status == "completed":
                    return self._summary(session, evaluation, reused_evaluation=True)

            chunks = self._create_chunks(
                session=session,
                snapshot=snapshot,
                pages_per_chunk=max(1, pages_per_chunk),
            )
            if evaluation is None:
                evaluation = PdfLlmEvaluationRun(
                    project_id=project_id,
                    pdf_document_id=document.id,
                    pdf_content_snapshot_id=snapshot.id,
                    pipeline_run_id=pipeline_run_id,
                    status="running",
                    provider=client.provider,
                    model=client.model,
                    chunk_prompt_template=chunk_step.prompt_template,
                    aggregation_prompt_template=aggregation_step.prompt_template,
                    aggregation_rendered_prompt=None,
                    aggregation_raw_response=None,
                    aggregation_status="pending",
                    aggregation_retry_count=0,
                    aggregation_error_message=None,
                    aggregation_input_tokens=0,
                    aggregation_output_tokens=0,
                    aggregation_total_tokens=0,
                    aggregation_estimated_cost=None,
                    final_score=None,
                    executive_summary=None,
                    gaps=[],
                    recommendations=[],
                    result_payload={},
                    error_message=None,
                    started_at=datetime.now(),
                    finished_at=None,
                )
                session.add(evaluation)
                session.flush()
            else:
                evaluation.status = "running"
                evaluation.error_message = None
                evaluation.finished_at = None

            existing_runs = {
                run.pdf_llm_chunk_id: run
                for run in session.scalars(
                    select(PdfLlmChunkRun).where(
                        PdfLlmChunkRun.pdf_llm_evaluation_run_id == evaluation.id
                    )
                ).all()
            }
            pending_chunks: list[tuple[PdfLlmChunk, bool]] = []
            reused_chunk_count = 0
            for chunk in chunks:
                prior_run = existing_runs.get(chunk.id)
                if prior_run is not None and prior_run.status == "completed":
                    reused_chunk_count += 1
                else:
                    pending_chunks.append((chunk, prior_run is not None))

            return _PreparedEvaluation(
                evaluation_id=evaluation.id,
                document=document,
                snapshot=snapshot,
                chunks=chunks,
                chunk_prompt_template=chunk_step.prompt_template,
                aggregation_prompt_template=aggregation_step.prompt_template,
                pending_chunks=pending_chunks,
                reused_chunk_count=reused_chunk_count,
            )

    @staticmethod
    def _find_latest_normalized_snapshot(
        session: Session, pdf_document_id: UUID
    ) -> PdfContentSnapshot | None:
        return session.scalar(
            select(PdfContentSnapshot)
            .where(PdfContentSnapshot.pdf_document_id == pdf_document_id)
            .where(PdfContentSnapshot.extractor_version.like("%+normalize-v1"))
            .where(PdfContentSnapshot.is_complete.is_(True))
            .order_by(PdfContentSnapshot.fetched_at.desc().nullslast(), PdfContentSnapshot.created_at.desc())
            .limit(1)
        )

    @staticmethod
    def _get_step(session: Session, code: str) -> LLMCriterionStep:
        step = session.scalar(
            select(LLMCriterionStep)
            .where(LLMCriterionStep.code == code)
            .where(LLMCriterionStep.is_active.is_(True))
            .limit(1)
        )
        if step is None:
            raise ValueError(f"Active PDF LLM prompt is missing: {code}")
        return step

    @staticmethod
    def _find_matching_evaluation(
        *,
        session: Session,
        snapshot_id: UUID,
        provider: str,
        model: str,
        chunk_prompt_template: str,
        aggregation_prompt_template: str,
    ) -> PdfLlmEvaluationRun | None:
        return session.scalar(
            select(PdfLlmEvaluationRun)
            .where(PdfLlmEvaluationRun.pdf_content_snapshot_id == snapshot_id)
            .where(PdfLlmEvaluationRun.provider == provider)
            .where(PdfLlmEvaluationRun.model == model)
            .where(PdfLlmEvaluationRun.chunk_prompt_template == chunk_prompt_template)
            .where(PdfLlmEvaluationRun.aggregation_prompt_template == aggregation_prompt_template)
            .order_by(PdfLlmEvaluationRun.created_at.desc())
            .limit(1)
        )

    def _create_chunks(
        self,
        *,
        session: Session,
        snapshot: PdfContentSnapshot,
        pages_per_chunk: int,
    ) -> list[PdfLlmChunk]:
        existing = list(
            session.scalars(
                select(PdfLlmChunk)
                .where(PdfLlmChunk.pdf_content_snapshot_id == snapshot.id)
                .order_by(PdfLlmChunk.sequence_number.asc())
            ).all()
        )
        if existing:
            return existing

        pages = PdfContentSnapshotPageRepository.find_by_snapshot_id(session, snapshot.id)
        generated: list[PdfLlmChunk] = []
        current: list[tuple[int, str, list[str]]] = []
        sequence = 1

        def flush_current() -> None:
            nonlocal current, sequence
            if not current:
                return
            content = "\n\n".join(markdown for _, markdown, _ in current).strip()
            notes = _unique_notes(note for _, _, page_notes in current for note in page_notes)
            page_start = current[0][0]
            page_end = current[-1][0]
            digest = _chunk_hash(page_start, page_end, content)
            generated.append(
                PdfLlmChunk(
                    pdf_content_snapshot_id=snapshot.id,
                    sequence_number=sequence,
                    page_start=page_start,
                    page_end=page_end,
                    markdown_content=content,
                    content_hash=digest,
                    estimated_input_tokens=_estimate_tokens(content),
                    extraction_notes=notes,
                )
            )
            sequence += 1
            current = []

        for page in pages:
            markdown = (page.normalized_markdown or page.raw_markdown or page.text_content or "").strip()
            if not markdown:
                continue
            notes = _page_notes(page.has_table, page.has_columns, page.normalization_warnings)
            for part in _split_large_markdown(markdown):
                current_tokens = sum(_estimate_tokens(item[1]) for item in current)
                if current and (
                    len(current) >= pages_per_chunk
                    or current_tokens + _estimate_tokens(part) > MAX_CHUNK_INPUT_TOKENS
                ):
                    flush_current()
                current.append((page.page_number, part, notes))
                if _estimate_tokens(part) >= MAX_CHUNK_INPUT_TOKENS:
                    flush_current()
        flush_current()
        if not generated:
            raise ValueError(f"No Markdown content was available for PDF snapshot: {snapshot.id}")
        session.add_all(generated)
        session.flush()
        return generated

    def _run_chunk(
        self,
        *,
        evaluation_id: UUID,
        chunk: PdfLlmChunk,
        prompt_template: str,
        payload: dict[str, object],
        client: LLMClient,
    ) -> tuple[dict[str, object] | None, bool]:
        rendered = _render_prompt(prompt_template, payload)
        with self._session_factory() as session:
            run = session.scalar(
                select(PdfLlmChunkRun)
                .where(PdfLlmChunkRun.pdf_llm_evaluation_run_id == evaluation_id)
                .where(PdfLlmChunkRun.pdf_llm_chunk_id == chunk.id)
                .limit(1)
            )
            if run is None:
                run = PdfLlmChunkRun(
                    pdf_llm_evaluation_run_id=evaluation_id,
                    pdf_llm_chunk_id=chunk.id,
                    status="pending",
                    prompt_template=prompt_template,
                    rendered_prompt=rendered,
                    raw_response=None,
                    parsed_output={},
                    error_message=None,
                    retry_count=0,
                    started_at=datetime.now(),
                    finished_at=None,
                )
                session.add(run)
            run.status = "running"
            run.prompt_template = prompt_template
            run.rendered_prompt = rendered
            run.raw_response = None
            run.parsed_output = {}
            run.error_message = None
            run.retry_count = 0
            run.started_at = datetime.now()
            run.finished_at = None

        retry_count = [0]
        try:
            generation = self._generate_with_retries(
                client,
                rendered,
                set_retry_count=lambda value: retry_count.__setitem__(0, value),
            )
            parsed = _parse_json_response(generation.text)
            with self._session_factory() as session:
                run = self._get_chunk_run(session, evaluation_id=evaluation_id, chunk_id=chunk.id)
                run.raw_response = generation.text
                run.parsed_output = parsed
                run.status = "completed"
                run.retry_count = retry_count[0]
                run.finished_at = datetime.now()
                self._set_usage(run, generation)
            return parsed, False
        except Exception as exc:
            with self._session_factory() as session:
                run = self._get_chunk_run(session, evaluation_id=evaluation_id, chunk_id=chunk.id)
                run.status = "failed"
                run.error_message = str(exc)
                run.retry_count = retry_count[0]
                run.finished_at = datetime.now()
            return None, should_halt_provider(exc)

    def _run_aggregate(
        self,
        *,
        evaluation_id: UUID,
        prompt_template: str,
        payload: dict[str, object],
        client: LLMClient,
    ) -> tuple[dict[str, object] | None, bool]:
        # Aggregation is represented by a synthetic zero-page chunk run only in the parent row;
        rendered = _render_prompt(prompt_template, payload)
        with self._session_factory() as session:
            evaluation = self._get_evaluation(session, evaluation_id)
            evaluation.aggregation_rendered_prompt = rendered
            evaluation.aggregation_status = "running"
            evaluation.aggregation_error_message = None
            evaluation.aggregation_retry_count = 0

        retry_count = [0]
        try:
            generation = self._generate_with_retries(
                client,
                rendered,
                set_retry_count=lambda value: retry_count.__setitem__(0, value),
            )
            parsed = _parse_json_response(generation.text)
            with self._session_factory() as session:
                evaluation = self._get_evaluation(session, evaluation_id)
                evaluation.aggregation_raw_response = generation.text
                evaluation.result_payload = parsed
                evaluation.aggregation_status = "completed"
                evaluation.aggregation_retry_count = retry_count[0]
                evaluation.aggregation_input_tokens = generation.input_tokens
                evaluation.aggregation_output_tokens = generation.output_tokens
                evaluation.aggregation_total_tokens = generation.total_tokens
                evaluation.aggregation_estimated_cost = generation.estimated_cost
                evaluation.cost_currency = generation.cost_currency
            return parsed, False
        except Exception as exc:
            with self._session_factory() as session:
                evaluation = self._get_evaluation(session, evaluation_id)
                evaluation.aggregation_status = "failed"
                evaluation.aggregation_error_message = str(exc)
                evaluation.aggregation_retry_count = retry_count[0]
            return None, should_halt_provider(exc)

    @staticmethod
    def _get_evaluation(session: Session, evaluation_id: UUID) -> PdfLlmEvaluationRun:
        evaluation = session.get(PdfLlmEvaluationRun, evaluation_id)
        if evaluation is None:
            raise ValueError(f"PDF LLM evaluation was not found: {evaluation_id}")
        return evaluation

    @staticmethod
    def _get_chunk_run(
        session: Session,
        *,
        evaluation_id: UUID,
        chunk_id: UUID,
    ) -> PdfLlmChunkRun:
        run = session.scalar(
            select(PdfLlmChunkRun)
            .where(PdfLlmChunkRun.pdf_llm_evaluation_run_id == evaluation_id)
            .where(PdfLlmChunkRun.pdf_llm_chunk_id == chunk_id)
            .limit(1)
        )
        if run is None:
            raise ValueError(f"PDF LLM chunk run was not found for chunk: {chunk_id}")
        return run

    def _chunk_progress(
        self,
        *,
        evaluation_id: UUID,
        chunks: list[PdfLlmChunk],
    ) -> tuple[list[dict[str, object]], list[str], str]:
        with self._session_factory() as session:
            return self._chunk_progress_in_session(
                session=session,
                evaluation_id=evaluation_id,
                chunks=chunks,
            )

    def _finalize_evaluation(
        self,
        *,
        evaluation_id: UUID,
        chunks: list[PdfLlmChunk],
        reused_chunk_count: int,
        retried_chunk_count: int,
        provider_halted: bool,
    ) -> PdfEvaluationSummary:
        """Store the final status and return a summary in a final short transaction."""
        with self._session_factory() as session:
            evaluation = self._get_evaluation(session, evaluation_id)
            completed_results, failed_page_ranges, _ = self._chunk_progress_in_session(
                session=session,
                evaluation_id=evaluation_id,
                chunks=chunks,
            )
            if failed_page_ranges:
                evaluation.status = "partial" if completed_results else "failed"
                evaluation.error_message = f"PDF chunks pending or failed: {', '.join(failed_page_ranges)}"
            elif evaluation.aggregation_status == "completed":
                aggregate = evaluation.result_payload
                evaluation.final_score = _int_or_none(aggregate.get("overall_geo_score"))
                evaluation.executive_summary = _string_or_none(aggregate.get("executive_summary"))
                evaluation.gaps = _string_list(aggregate.get("critical_gaps"))
                recommendations = aggregate.get("recommendations")
                evaluation.recommendations = recommendations if isinstance(recommendations, list) else []
                evaluation.status = "completed"
                evaluation.error_message = None
            else:
                evaluation.status = "partial"
                evaluation.error_message = (
                    evaluation.aggregation_error_message or "PDF aggregation request failed"
                )
            evaluation.finished_at = datetime.now()
            self._update_usage(session, evaluation)
            return self._summary(
                session,
                evaluation,
                reused_chunk_count=reused_chunk_count,
                retried_chunk_count=retried_chunk_count,
                provider_halted=provider_halted,
            )

    @staticmethod
    def _chunk_progress_in_session(
        *,
        session: Session,
        evaluation_id: UUID,
        chunks: list[PdfLlmChunk],
    ) -> tuple[list[dict[str, object]], list[str], str]:
        evaluation = PdfLlmEvaluator._get_evaluation(session, evaluation_id)
        runs_by_chunk_id = {
            run.pdf_llm_chunk_id: run
            for run in session.scalars(
                select(PdfLlmChunkRun).where(
                    PdfLlmChunkRun.pdf_llm_evaluation_run_id == evaluation_id
                )
            ).all()
        }
        completed_results = [
            {"page_range": _page_range(chunk), **runs_by_chunk_id[chunk.id].parsed_output}
            for chunk in chunks
            if chunk.id in runs_by_chunk_id and runs_by_chunk_id[chunk.id].status == "completed"
        ]
        failed_page_ranges = [
            _page_range(chunk)
            for chunk in chunks
            if chunk.id not in runs_by_chunk_id or runs_by_chunk_id[chunk.id].status != "completed"
        ]
        return completed_results, failed_page_ranges, evaluation.aggregation_status

    def _generate_with_retries(
        self,
        client: LLMClient,
        prompt: str,
        set_retry_count: Callable[[int], None],
    ) -> LLMGeneration:
        last_error: Exception | None = None
        for attempt in range(MAX_LLM_ATTEMPTS):
            try:
                generate_with_usage = getattr(client, "generate_with_usage", None)
                generation = (
                    generate_with_usage(prompt)
                    if callable(generate_with_usage)
                    else LLMGeneration(text=client.generate(prompt))
                )
                set_retry_count(attempt)
                return generation
            except Exception as exc:
                last_error = exc
                if not is_retryable_provider_error(exc) or attempt == MAX_LLM_ATTEMPTS - 1:
                    set_retry_count(attempt)
                    raise
                set_retry_count(attempt + 1)
                self._sleep(RETRY_DELAYS_SECONDS[attempt])
        assert last_error is not None
        raise last_error

    @staticmethod
    def _set_usage(run: PdfLlmChunkRun, generation: LLMGeneration) -> None:
        run.input_tokens = generation.input_tokens
        run.output_tokens = generation.output_tokens
        run.total_tokens = generation.total_tokens
        run.estimated_cost = generation.estimated_cost
        run.cost_currency = generation.cost_currency

    @staticmethod
    def _update_usage(session: Session, evaluation: PdfLlmEvaluationRun) -> None:
        chunk_runs = list(
            session.scalars(
                select(PdfLlmChunkRun).where(PdfLlmChunkRun.pdf_llm_evaluation_run_id == evaluation.id)
            ).all()
        )
        costs = [row.estimated_cost for row in chunk_runs if row.estimated_cost is not None]
        evaluation.input_tokens = sum(row.input_tokens for row in chunk_runs) + evaluation.aggregation_input_tokens
        evaluation.output_tokens = sum(row.output_tokens for row in chunk_runs) + evaluation.aggregation_output_tokens
        evaluation.total_tokens = sum(row.total_tokens for row in chunk_runs) + evaluation.aggregation_total_tokens
        total_cost = sum(costs, Decimal("0")) + (evaluation.aggregation_estimated_cost or Decimal("0"))
        evaluation.estimated_cost = total_cost if costs or evaluation.aggregation_estimated_cost is not None else None
        if evaluation.cost_currency is None:
            evaluation.cost_currency = next((row.cost_currency for row in chunk_runs if row.cost_currency), None)

    @staticmethod
    def _summary(
        session: Session,
        evaluation: PdfLlmEvaluationRun,
        *,
        reused_chunk_count: int = 0,
        retried_chunk_count: int = 0,
        reused_evaluation: bool = False,
        provider_halted: bool = False,
    ) -> PdfEvaluationSummary:
        chunk_runs = list(
            session.scalars(
                select(PdfLlmChunkRun).where(
                    PdfLlmChunkRun.pdf_llm_evaluation_run_id == evaluation.id
                )
            ).all()
        )
        processed_count = sum(run.status == "completed" for run in chunk_runs)
        total_count = len(
            list(
                session.scalars(
                    select(PdfLlmChunk.id).where(PdfLlmChunk.pdf_content_snapshot_id == evaluation.pdf_content_snapshot_id)
                ).all()
            )
        )
        failed_count = sum(run.status == "failed" for run in chunk_runs)
        return PdfEvaluationSummary(
            evaluation_run_id=evaluation.id,
            pdf_document_id=evaluation.pdf_document_id,
            snapshot_id=evaluation.pdf_content_snapshot_id,
            status=evaluation.status,
            chunk_count=total_count,
            processed_chunk_count=processed_count,
            reused_chunk_count=reused_chunk_count,
            retried_chunk_count=retried_chunk_count,
            retry_count=sum(run.retry_count for run in chunk_runs)
            + evaluation.aggregation_retry_count,
            failed_chunk_count=failed_count,
            aggregate_status=evaluation.aggregation_status,
            final_score=evaluation.final_score,
            input_tokens=evaluation.input_tokens,
            output_tokens=evaluation.output_tokens,
            total_tokens=evaluation.total_tokens,
            estimated_cost=evaluation.estimated_cost,
            reused_evaluation=reused_evaluation,
            provider_halted=provider_halted,
        )

    @staticmethod
    def _chunk_payload(
        *, document: PdfDocument, snapshot: PdfContentSnapshot, chunk: PdfLlmChunk
    ) -> dict[str, object]:
        return {
            "document_title": snapshot.title or snapshot.file_name or "Untitled PDF",
            "document_url": snapshot.final_url or document.pdf_url,
            "document_page_count": snapshot.page_count or chunk.page_end,
            "page_start": chunk.page_start,
            "page_end": chunk.page_end,
            "extraction_notes": "; ".join(chunk.extraction_notes) or "None",
            "content": chunk.markdown_content,
        }

    @staticmethod
    def _aggregate_payload(
        *,
        document: PdfDocument,
        snapshot: PdfContentSnapshot,
        chunks: list[PdfLlmChunk],
        results: list[dict[str, object]],
        failed_page_ranges: list[str],
    ) -> dict[str, object]:
        notes = _snapshot_notes(snapshot)
        if failed_page_ranges:
            notes.append(f"LLM evaluation failed for pages: {', '.join(failed_page_ranges)}")
        return {
            "document_title": snapshot.title or snapshot.file_name or "Untitled PDF",
            "document_url": snapshot.final_url or document.pdf_url,
            "document_page_count": snapshot.page_count or max(chunk.page_end for chunk in chunks),
            "processed_chunk_count": len(results),
            "total_chunk_count": len(chunks),
            "extraction_notes": "; ".join(notes) or "None",
            "chunk_evaluations": json.dumps(results, ensure_ascii=False),
        }


def _estimate_tokens(content: str) -> int:
    return max(1, (len(content) + 3) // 4)


def _split_large_markdown(markdown: str) -> list[str]:
    if _estimate_tokens(markdown) <= MAX_CHUNK_INPUT_TOKENS:
        return [markdown]
    paragraphs = [part.strip() for part in markdown.split("\n\n") if part.strip()]
    parts: list[str] = []
    buffer: list[str] = []
    for paragraph in paragraphs:
        if buffer and _estimate_tokens("\n\n".join(buffer + [paragraph])) > MAX_CHUNK_INPUT_TOKENS:
            parts.append("\n\n".join(buffer))
            buffer = []
        if _estimate_tokens(paragraph) > MAX_CHUNK_INPUT_TOKENS:
            width = MAX_CHUNK_INPUT_TOKENS * 4
            parts.extend(paragraph[index : index + width] for index in range(0, len(paragraph), width))
        else:
            buffer.append(paragraph)
    if buffer:
        parts.append("\n\n".join(buffer))
    return parts or [markdown]


def _page_notes(has_table: bool, has_columns: bool, warnings: list[str]) -> list[str]:
    notes = list(warnings or [])
    if has_table:
        notes.append("Contains table layout")
    if has_columns:
        notes.append("Contains multi-column layout")
    return _unique_notes(notes)


def _snapshot_notes(snapshot: PdfContentSnapshot) -> list[str]:
    notes: list[str] = []
    if snapshot.pages_ocr_processed:
        notes.append(f"OCR processed pages: {', '.join(map(str, snapshot.pages_ocr_processed))}")
    if snapshot.pages_with_tables:
        notes.append(f"Table layout pages: {', '.join(map(str, snapshot.pages_with_tables))}")
    if snapshot.pages_with_columns:
        notes.append(f"Multi-column layout pages: {', '.join(map(str, snapshot.pages_with_columns))}")
    return notes


def _unique_notes(notes: Any) -> list[str]:
    return list(dict.fromkeys(str(note) for note in notes if str(note).strip()))


def _chunk_hash(page_start: int, page_end: int, content: str) -> str:
    return hashlib.sha256(f"{page_start}:{page_end}:{content}".encode()).hexdigest()


def _page_range(chunk: PdfLlmChunk) -> str:
    return str(chunk.page_start) if chunk.page_start == chunk.page_end else f"{chunk.page_start}-{chunk.page_end}"


def _render_prompt(template: str, values: dict[str, object]) -> str:
    rendered = template
    for key, value in values.items():
        rendered = rendered.replace("{{" + key + "}}", str(value))
    return rendered


def _parse_json_response(raw: str) -> dict[str, object]:
    candidate = raw.strip()
    if candidate.startswith("```"):
        candidate = candidate.split("\n", 1)[1] if "\n" in candidate else ""
        if candidate.endswith("```"):
            candidate = candidate[:-3]
    parsed = json.loads(candidate.strip())
    if not isinstance(parsed, dict):
        raise ValueError("LLM response must be a JSON object")
    return parsed


def _int_or_none(value: object) -> int | None:
    if isinstance(value, bool):
        return None
    if not isinstance(value, (int, float, str)):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _string_or_none(value: object) -> str | None:
    return value.strip() if isinstance(value, str) and value.strip() else None


def _string_list(value: object) -> list[str]:
    return [item for item in value if isinstance(item, str)] if isinstance(value, list) else []
