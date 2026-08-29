from __future__ import annotations

from uuid import UUID

from prefect import flow, get_run_logger, task

from infra.db.session import get_session

from .client import GeminiClient, LLMConfigurationError
from .content_aggregation import ContentAggregationEvaluator


@task(name="aggregate-project-pages-with-llm")
def aggregate_project_pages_task(
    project_id: UUID,
    url_ids: list[UUID],
    force: bool = False,
    pipeline_run_id: UUID | None = None,
) -> list[dict[str, object]] | dict[str, object]:
    if not url_ids:
        return []
    try:
        client = GeminiClient()
    except LLMConfigurationError as exc:
        get_run_logger().warning("page_content_aggregation_skipped_not_configured: %s", exc)
        return {"skipped": True, "skip_reason": str(exc), "provider": "gemini"}

    with get_session() as session:
        summaries = ContentAggregationEvaluator().aggregate_pages(
            session,
            project_id=project_id,
            url_ids=url_ids,
            client=client,
            force=force,
            pipeline_run_id=pipeline_run_id,
        )
        return [
            {
                "evaluation_run_id": str(summary.evaluation_run_id),
                "url_id": str(summary.url_id),
                "status": summary.status,
                "linked_pdf_count": summary.linked_pdf_count,
                "unavailable_pdf_count": summary.unavailable_pdf_count,
                "reused": summary.reused,
                "provider": summary.provider,
                "model": summary.model,
                "input_tokens": summary.input_tokens,
                "output_tokens": summary.output_tokens,
                "total_tokens": summary.total_tokens,
                "estimated_cost": (
                    str(summary.estimated_cost) if summary.estimated_cost is not None else None
                ),
                "retry_count": summary.retry_count,
                "provider_halted": summary.provider_halted,
                "cost_currency": "USD" if summary.estimated_cost is not None else None,
            }
            for summary in summaries
        ]


@flow(name="page-content-aggregation-flow")
async def page_content_aggregation_flow(
    project_id: UUID,
    url_ids: list[UUID],
    force: bool = False,
    pipeline_run_id: UUID | str | None = None,
) -> list[dict[str, object]] | dict[str, object]:
    return aggregate_project_pages_task(
        project_id=project_id,
        url_ids=url_ids,
        force=force,
        pipeline_run_id=_uuid_or_none(pipeline_run_id),
    )


@task(name="aggregate-project-content-with-llm")
def aggregate_project_content_task(
    project_id: UUID,
    page_evaluation_run_ids: list[UUID],
    force: bool = False,
    pipeline_run_id: UUID | None = None,
) -> dict[str, object]:
    if not page_evaluation_run_ids:
        return {
            "skipped": True,
            "skip_reason": "No eligible page-content evaluations",
            "page_count": 0,
        }
    try:
        client = GeminiClient()
    except LLMConfigurationError as exc:
        get_run_logger().warning("project_content_aggregation_skipped_not_configured: %s", exc)
        return {"skipped": True, "skip_reason": str(exc), "provider": "gemini"}

    with get_session() as session:
        summary = ContentAggregationEvaluator().aggregate_project(
            session,
            project_id=project_id,
            page_evaluation_run_ids=page_evaluation_run_ids,
            client=client,
            force=force,
            pipeline_run_id=pipeline_run_id,
        )
        return {
            "evaluation_run_id": str(summary.evaluation_run_id),
            "status": summary.status,
            "page_count": summary.page_count,
            "unavailable_page_count": summary.unavailable_page_count,
            "reused": summary.reused,
            "provider": summary.provider,
            "model": summary.model,
            "input_tokens": summary.input_tokens,
            "output_tokens": summary.output_tokens,
            "total_tokens": summary.total_tokens,
            "estimated_cost": (
                str(summary.estimated_cost) if summary.estimated_cost is not None else None
            ),
            "retry_count": summary.retry_count,
            "cost_currency": "USD" if summary.estimated_cost is not None else None,
            "report_ready": summary.status == "completed",
        }


@flow(name="project-content-aggregation-flow")
async def project_content_aggregation_flow(
    project_id: UUID,
    page_evaluation_run_ids: list[UUID],
    force: bool = False,
    pipeline_run_id: UUID | str | None = None,
) -> dict[str, object]:
    return aggregate_project_content_task(
        project_id=project_id,
        page_evaluation_run_ids=page_evaluation_run_ids,
        force=force,
        pipeline_run_id=_uuid_or_none(pipeline_run_id),
    )


def _uuid_or_none(value: UUID | str | None) -> UUID | None:
    return UUID(value) if isinstance(value, str) else value
