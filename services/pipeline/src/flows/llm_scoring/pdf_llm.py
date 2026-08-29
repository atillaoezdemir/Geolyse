from __future__ import annotations

from decimal import Decimal
from uuid import UUID

from prefect import flow, get_run_logger, tags, task

from infra.db.session import get_session

from .client import GeminiClient, LLMConfigurationError
from .content_aggregation import find_eligible_pdf_document_ids
from .pdf_evaluator import PdfEvaluationSummary, PdfLlmEvaluator


DEFAULT_PDF_LLM_BATCH_SIZE = 5


@task(name="select-eligible-pdf-documents-for-llm")
def select_eligible_pdf_documents_task(project_id: UUID, url_ids: list[UUID]) -> list[UUID]:
    """Select document IDs in a short transaction before any LLM task is submitted."""
    with get_session() as session:
        return find_eligible_pdf_document_ids(
            session,
            project_id=project_id,
            url_ids=url_ids,
        )


@task(name="evaluate-single-pdf-with-llm")
def evaluate_pdf_document_task(
    project_id: UUID,
    pdf_document_id: UUID,
    force: bool = False,
    pipeline_run_id: UUID | None = None,
) -> dict[str, object]:
    """Evaluate one PDF and return a durable, Prefect-addressable document result."""
    logger = get_run_logger()
    client = GeminiClient()
    try:
        summary = PdfLlmEvaluator().evaluate_document(
            project_id=project_id,
            pdf_document_id=pdf_document_id,
            client=client,
            force=force,
            pipeline_run_id=pipeline_run_id,
        )
        return _summary_to_result(summary, client=client)
    except Exception as exc:
        logger.exception(
            "pdf_llm_document_failed",
            extra={"pdf_document_id": str(pdf_document_id), "project_id": str(project_id)},
        )
        return {
            "pdf_document_id": str(pdf_document_id),
            "status": "failed",
            "error": str(exc),
            **_prefect_provenance(),
        }


@flow(name="project-pdf-geo-evaluation-flow")
def project_pdf_geo_evaluation_flow(
    project_id: UUID,
    url_ids: list[UUID],
    force: bool = False,
    pipeline_run_id: UUID | str | None = None,
    pdf_batch_size: int = DEFAULT_PDF_LLM_BATCH_SIZE,
) -> dict[str, object]:
    logger = get_run_logger()
    if pdf_batch_size <= 0:
        raise ValueError("pdf_batch_size must be greater than zero")
    if not url_ids:
        return _project_metrics([])
    try:
        # Validate configuration once before spawning document tasks. Each task creates its
        # own client so no mutable provider object crosses task boundaries.
        GeminiClient()
    except LLMConfigurationError as exc:
        logger.warning("pdf_llm_evaluation_skipped_not_configured: %s", exc)
        return {"skipped": True, "skip_reason": str(exc), "provider": "gemini"}

    resolved_pipeline_run_id = UUID(pipeline_run_id) if isinstance(pipeline_run_id, str) else pipeline_run_id
    project_tag = f"project:{project_id}"
    with tags(project_tag):
        document_ids = select_eligible_pdf_documents_task.submit(
            project_id=project_id,
            url_ids=url_ids,
        ).result()

    results: list[dict[str, object]] = []
    for start in range(0, len(document_ids), pdf_batch_size):
        document_batch = document_ids[start : start + pdf_batch_size]
        with tags(project_tag):
            futures = [
                evaluate_pdf_document_task.submit(
                    project_id=project_id,
                    pdf_document_id=document_id,
                    force=force,
                    pipeline_run_id=resolved_pipeline_run_id,
                )
                for document_id in document_batch
            ]
        batch_results = [future.result() for future in futures]
        results.extend(batch_results)
        if any(result.get("provider_halted") is True for result in batch_results):
            for document_id in document_ids[start + len(document_batch) :]:
                results.append(
                    {
                        "pdf_document_id": str(document_id),
                        "status": "waiting_for_inputs",
                        "error": "LLM provider unavailable; evaluation was not attempted",
                        "provider_halted": True,
                    }
                )
            break

    return _project_metrics(results)


@flow(name="pdf-document-geo-evaluation-flow")
def pdf_document_geo_evaluation_flow(
    project_id: UUID,
    pdf_document_id: UUID,
    force: bool = False,
    pipeline_run_id: UUID | str | None = None,
) -> dict[str, object]:
    logger = get_run_logger()
    try:
        return evaluate_pdf_document_task(
            project_id=project_id,
            pdf_document_id=pdf_document_id,
            force=force,
            pipeline_run_id=UUID(pipeline_run_id) if isinstance(pipeline_run_id, str) else pipeline_run_id,
        )
    except LLMConfigurationError as exc:
        logger.warning("pdf_llm_evaluation_skipped_not_configured: %s", exc)
        return {"skipped": True, "skip_reason": str(exc), "provider": "gemini"}


def _summary_to_result(summary: PdfEvaluationSummary, *, client: GeminiClient) -> dict[str, object]:
    return {
        "evaluation_run_id": str(summary.evaluation_run_id),
        "pdf_document_id": str(summary.pdf_document_id),
        "snapshot_id": str(summary.snapshot_id),
        "status": summary.status,
        "chunk_count": summary.chunk_count,
        "completed_chunk_count": summary.processed_chunk_count,
        "failed_chunk_count": summary.failed_chunk_count,
        "reused_chunk_count": summary.reused_chunk_count,
        "retried_chunk_count": summary.retried_chunk_count,
        "retry_count": summary.retry_count,
        "aggregate_status": summary.aggregate_status,
        "final_score": summary.final_score,
        "reused": summary.reused_evaluation,
        "provider": client.provider,
        "model": client.model,
        "input_tokens": 0 if summary.reused_evaluation else summary.input_tokens,
        "output_tokens": 0 if summary.reused_evaluation else summary.output_tokens,
        "total_tokens": 0 if summary.reused_evaluation else summary.total_tokens,
        "estimated_cost": (
            None
            if summary.reused_evaluation or summary.estimated_cost is None
            else str(summary.estimated_cost)
        ),
        "cost_currency": None if summary.reused_evaluation else "USD",
        "provider_halted": summary.provider_halted,
        **_prefect_provenance(),
    }


def _project_metrics(results: list[dict[str, object]]) -> dict[str, object]:
    completed = sum(result.get("status") == "completed" for result in results)
    partial = sum(result.get("status") == "partial" for result in results)
    failed = sum(result.get("status") == "failed" for result in results)
    waiting = sum(result.get("status") == "waiting_for_inputs" for result in results)
    costs = [
        Decimal(str(result["estimated_cost"]))
        for result in results
        if result.get("estimated_cost") is not None
    ]
    first_provider = next((result.get("provider") for result in results if result.get("provider")), None)
    first_model = next((result.get("model") for result in results if result.get("model")), None)
    return {
        "selected_pdf_count": len(results),
        "completed_pdf_count": completed,
        "partial_pdf_count": partial,
        "failed_pdf_count": failed,
        "waiting_pdf_count": waiting,
        "retry_count": sum(_result_int(result, "retry_count") for result in results),
        "input_tokens": sum(_result_int(result, "input_tokens") for result in results),
        "output_tokens": sum(_result_int(result, "output_tokens") for result in results),
        "total_tokens": sum(_result_int(result, "total_tokens") for result in results),
        "estimated_cost": str(sum(costs, Decimal("0"))) if costs else None,
        "cost_currency": "USD" if costs else None,
        "provider": first_provider,
        "model": first_model,
        "document_metrics": results,
    }


def _prefect_provenance() -> dict[str, str | None]:
    try:
        from prefect.runtime import flow_run, task_run

        return {
            "prefect_flow_run_id": str(flow_run.id) if flow_run.id else None,
            "prefect_task_run_id": str(task_run.id) if task_run.id else None,
        }
    except Exception:
        return {"prefect_flow_run_id": None, "prefect_task_run_id": None}


def _result_int(result: dict[str, object], key: str) -> int:
    value = result.get(key)
    if isinstance(value, (int, float, str)):
        try:
            return int(value)
        except ValueError:
            return 0
    return 0
