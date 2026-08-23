from __future__ import annotations

from uuid import UUID

from prefect import flow, get_run_logger, task

from infra.db.session import get_session

from .client import GeminiClient, LLMConfigurationError
from .pdf_evaluator import PdfLlmEvaluator
from .content_aggregation import find_eligible_pdf_document_ids


@task(name="evaluate-single-pdf-with-llm")
def evaluate_pdf_document_task(
    project_id: UUID,
    pdf_document_id: UUID,
    force: bool = False,
    pipeline_run_id: UUID | None = None,
) -> dict[str, object]:
    client = GeminiClient()
    with get_session() as session:
        summary = PdfLlmEvaluator().evaluate_document(
            session=session,
            project_id=project_id,
            pdf_document_id=pdf_document_id,
            client=client,
            force=force,
            pipeline_run_id=pipeline_run_id,
        )
        return {
            "evaluation_run_id": str(summary.evaluation_run_id),
            "pdf_document_id": str(summary.pdf_document_id),
            "snapshot_id": str(summary.snapshot_id),
            "status": summary.status,
            "chunk_count": summary.chunk_count,
            "processed_chunk_count": summary.processed_chunk_count,
            "reused_chunk_count": summary.reused_chunk_count,
            "retried_chunk_count": summary.retried_chunk_count,
            "retry_count": summary.retry_count,
            "failed_chunk_count": summary.failed_chunk_count,
            "aggregate_status": summary.aggregate_status,
            "final_score": summary.final_score,
            "input_tokens": summary.input_tokens,
            "output_tokens": summary.output_tokens,
            "total_tokens": summary.total_tokens,
            "estimated_cost": str(summary.estimated_cost) if summary.estimated_cost is not None else None,
            "reused": summary.reused_evaluation,
            "provider_halted": summary.provider_halted,
        }


@task(name="evaluate-project-pdfs-with-llm")
def evaluate_project_pdfs_task(
    project_id: UUID,
    url_ids: list[UUID],
    force: bool = False,
    pipeline_run_id: UUID | None = None,
) -> list[dict[str, object]] | dict[str, object]:
    logger = get_run_logger()
    if not url_ids:
        return []
    try:
        client = GeminiClient()
    except LLMConfigurationError as exc:
        logger.warning("pdf_llm_evaluation_skipped_not_configured: %s", exc)
        return {"skipped": True, "skip_reason": str(exc), "provider": "gemini"}

    results: list[dict[str, object]] = []
    evaluator = PdfLlmEvaluator()
    with get_session() as session:
        document_ids = find_eligible_pdf_document_ids(
            session,
            project_id=project_id,
            url_ids=url_ids,
        )
    for index, document_id in enumerate(document_ids):
        try:
            # One document is one durable transaction. A later PDF failure or worker stop
            # must not roll back PDFs that have already completed.
            with get_session() as session:
                summary = evaluator.evaluate_document(
                    session=session,
                    project_id=project_id,
                    pdf_document_id=document_id,
                    client=client,
                    force=force,
                    pipeline_run_id=pipeline_run_id,
                )
                results.append(
                    {
                        "evaluation_run_id": str(summary.evaluation_run_id),
                        "pdf_document_id": str(summary.pdf_document_id),
                        "status": summary.status,
                        "chunk_count": summary.chunk_count,
                        "completed_chunk_count": summary.processed_chunk_count,
                        "failed_chunk_count": summary.failed_chunk_count,
                        "reused_chunk_count": summary.reused_chunk_count,
                        "retry_count": summary.retry_count,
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
                        "cost_currency": (
                            None if summary.reused_evaluation else "USD"
                        ),
                        "provider_halted": summary.provider_halted,
                    }
                )
            if summary.provider_halted:
                logger.warning(
                    "pdf_llm_batch_halted",
                    extra={
                        "pdf_document_id": str(document_id),
                        "project_id": str(project_id),
                        "remaining_pdf_count": len(document_ids) - index - 1,
                    },
                )
                for waiting_document_id in document_ids[index + 1 :]:
                    results.append(
                        {
                            "pdf_document_id": str(waiting_document_id),
                            "status": "waiting_for_inputs",
                            "error": "LLM provider unavailable; evaluation was not attempted",
                            "provider": client.provider,
                            "model": client.model,
                            "provider_halted": True,
                        }
                    )
                break
        except Exception as exc:
            logger.exception(
                "pdf_llm_document_failed",
                extra={"pdf_document_id": str(document_id), "project_id": str(project_id)},
            )
            results.append(
                {
                    "pdf_document_id": str(document_id),
                    "status": "failed",
                    "error": str(exc),
                    "provider": client.provider,
                    "model": client.model,
                    "provider_halted": False,
                }
            )
    return results


@flow(name="project-pdf-geo-evaluation-flow")
async def project_pdf_geo_evaluation_flow(
    project_id: UUID,
    url_ids: list[UUID],
    force: bool = False,
    pipeline_run_id: UUID | str | None = None,
) -> list[dict[str, object]] | dict[str, object]:
    return evaluate_project_pdfs_task(
        project_id=project_id,
        url_ids=url_ids,
        force=force,
        pipeline_run_id=UUID(pipeline_run_id)
        if isinstance(pipeline_run_id, str)
        else pipeline_run_id,
    )


@flow(name="pdf-document-geo-evaluation-flow")
async def pdf_document_geo_evaluation_flow(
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
