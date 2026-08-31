from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from prefect import flow, get_run_logger, tags, task

from .client import GeminiClient, LLMConfigurationError, should_halt_provider
from .content_aggregation import ContentAggregationEvaluator, PageAggregationSummary


DEFAULT_PAGE_AGGREGATION_BATCH_SIZE = 5


@task(name="aggregate-single-page-content-with-llm")
def aggregate_single_page_content_task(
    project_id: UUID,
    url_id: UUID,
    force: bool = False,
    pipeline_run_id: UUID | None = None,
) -> dict[str, object]:
    """Aggregate one page and its linked PDF evaluations in a visible Prefect task."""
    logger = get_run_logger()
    try:
        client = GeminiClient()
    except LLMConfigurationError as exc:
        logger.warning("page_content_aggregation_skipped_not_configured: %s", exc)
        return _waiting_result(
            url_id=url_id,
            error=str(exc),
            provider="gemini",
            provider_halted=True,
        )

    try:
        summary = ContentAggregationEvaluator().aggregate_pages(
            project_id=project_id,
            url_ids=[url_id],
            client=client,
            force=force,
            pipeline_run_id=pipeline_run_id,
        )[0]
        return _page_summary_to_result(summary)
    except Exception as exc:
        logger.exception(
            "page_content_aggregation_failed",
            extra={"project_id": str(project_id), "url_id": str(url_id)},
        )
        return {
            "url_id": str(url_id),
            "status": "failed",
            "error": str(exc),
            "provider": client.provider,
            "model": client.model,
            "provider_halted": should_halt_provider(exc),
            **_prefect_provenance(),
        }


@flow(name="page-content-aggregation-flow")
async def page_content_aggregation_flow(
    project_id: UUID,
    url_ids: list[UUID],
    force: bool = False,
    pipeline_run_id: UUID | str | None = None,
    page_aggregation_batch_size: int | None = None,
) -> list[dict[str, object]] | dict[str, object]:
    if not url_ids:
        return []
    batch_size = _resolve_page_aggregation_batch_size(page_aggregation_batch_size)
    logger = get_run_logger()
    try:
        GeminiClient()
    except LLMConfigurationError as exc:
        logger.warning("page_content_aggregation_skipped_not_configured: %s", exc)
        return {"skipped": True, "skip_reason": str(exc), "provider": "gemini"}

    resolved_pipeline_run_id = _uuid_or_none(pipeline_run_id)
    project_tag = f"project:{project_id}"
    results: list[dict[str, object]] = []
    for start in range(0, len(url_ids), batch_size):
        url_batch = url_ids[start : start + batch_size]
        with tags(project_tag):
            futures = [
                _submit_page_aggregation_task(
                    project_id=project_id,
                    url_id=url_id,
                    force=force,
                    pipeline_run_id=resolved_pipeline_run_id,
                )
                for url_id in url_batch
            ]
        batch_results = [future.result() for future in futures]
        results.extend(batch_results)
        if any(result.get("provider_halted") is True for result in batch_results):
            for url_id in url_ids[start + len(url_batch) :]:
                results.append(
                    _waiting_result(
                        url_id=url_id,
                        error="LLM provider unavailable; aggregation was not attempted",
                        provider="gemini",
                        provider_halted=True,
                    )
                )
            break
    return results


def _page_summary_to_result(summary: PageAggregationSummary) -> dict[str, object]:
    return {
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
        "estimated_cost": str(summary.estimated_cost) if summary.estimated_cost is not None else None,
        "retry_count": summary.retry_count,
        "provider_halted": summary.provider_halted,
        "cost_currency": "USD" if summary.estimated_cost is not None else None,
        **_prefect_provenance(),
    }


def _waiting_result(
    *,
    url_id: UUID,
    error: str,
    provider: str,
    provider_halted: bool,
) -> dict[str, object]:
    return {
        "url_id": str(url_id),
        "status": "waiting_for_inputs",
        "error": error,
        "provider": provider,
        "provider_halted": provider_halted,
        **_prefect_provenance(),
    }


def _resolve_page_aggregation_batch_size(value: int | None) -> int:
    if value is None:
        value = int(
            os.getenv(
                "PAGE_AGGREGATION_BATCH_SIZE",
                str(DEFAULT_PAGE_AGGREGATION_BATCH_SIZE),
            )
        )
    if value <= 0:
        raise ValueError("page_aggregation_batch_size must be greater than zero")
    return value


def _submit_page_aggregation_task(**kwargs: Any) -> Any:
    """Submit in Prefect while keeping flow.fn tests deterministic."""
    try:
        return aggregate_single_page_content_task.submit(**kwargs)
    except RuntimeError:
        return _ImmediateTaskResult(aggregate_single_page_content_task.fn(**kwargs))


@dataclass(frozen=True)
class _ImmediateTaskResult:
    value: dict[str, object]

    def result(self) -> dict[str, object]:
        return self.value


def _prefect_provenance() -> dict[str, str | None]:
    try:
        from prefect.runtime import flow_run, task_run

        return {
            "prefect_flow_run_id": str(flow_run.id) if flow_run.id else None,
            "prefect_task_run_id": str(task_run.id) if task_run.id else None,
        }
    except Exception:
        return {"prefect_flow_run_id": None, "prefect_task_run_id": None}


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

    summary = ContentAggregationEvaluator().aggregate_project(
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
