from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any
from uuid import UUID

from prefect import flow, get_run_logger, tags, task

from .client import GeminiClient, LLMConfigurationError, should_halt_provider
from .evaluator import EvaluationSummary, HtmlPageEvaluator


DEFAULT_HTML_LLM_PAGE_BATCH_SIZE = 5


@task(name="discover-html-pages-for-llm")
def discover_html_pages_for_llm_task(
    project_id: UUID,
    limit: int = 20,
    force: bool = False,
    url_ids: list[UUID] | None = None,
) -> list[UUID]:
    """Resolve the stable, eligible HTML page scope in one short DB transaction."""
    client = GeminiClient()
    return HtmlPageEvaluator().discover_page_ids(
        project_id=project_id,
        limit=limit,
        force=force,
        url_ids=url_ids,
        provider=client.provider,
        model=client.model,
    )


@task(name="evaluate-single-html-page-with-llm")
def evaluate_single_html_page_task(
    project_id: UUID,
    url_id: UUID,
    pipeline_run_id: UUID | None = None,
) -> dict[str, object]:
    logger = get_run_logger()
    try:
        client = GeminiClient()
    except LLMConfigurationError as exc:
        logger.warning(
            "llm_evaluation_skipped_not_configured",
            extra={
                "project_id": str(project_id),
                "pipeline_run_id": str(pipeline_run_id) if pipeline_run_id else None,
                "provider": "gemini",
                "reason": str(exc),
            },
        )
        return _waiting_result(
            url_id=url_id,
            error=str(exc),
            provider="gemini",
            provider_halted=True,
        )

    try:
        summary = HtmlPageEvaluator().evaluate_page(
            page_id=url_id,
            client=client,
            pipeline_run_id=pipeline_run_id,
        )
        return _summary_to_dict(summary)
    except Exception as exc:
        logger.exception(
            "html_llm_page_evaluation_failed",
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


@flow(name="page-level-geo-evaluation-flow")
async def page_level_geo_evaluation_flow(
    project_id: UUID,
    limit: int = 20,
    force: bool = False,
    url_ids: list[UUID] | None = None,
    pipeline_run_id: UUID | str | None = None,
    html_llm_page_batch_size: int | None = None,
) -> list[dict[str, object]] | dict[str, object]:
    logger = get_run_logger()
    logger.info("Starting page-level GEO evaluation for project_id=%s", project_id)
    try:
        GeminiClient()
    except LLMConfigurationError as exc:
        logger.warning(
            "page_level_geo_evaluation_skipped",
            extra={
                "project_id": str(project_id),
                "pipeline_run_id": str(pipeline_run_id) if pipeline_run_id else None,
                "provider": "gemini",
                "reason": str(exc),
            },
        )
        return {
            "skipped": True,
            "skip_reason": str(exc),
            "page_count": 0,
            "provider": "gemini",
        }

    resolved_pipeline_run_id = _uuid_or_none(pipeline_run_id)
    project_tag = f"project:{project_id}"
    with tags(project_tag):
        page_ids = discover_html_pages_for_llm_task(
            project_id=project_id,
            limit=limit,
            force=force,
            url_ids=url_ids,
        )
    if not page_ids:
        return []

    batch_size = _resolve_html_llm_page_batch_size(html_llm_page_batch_size)
    results: list[dict[str, object]] = []
    for start in range(0, len(page_ids), batch_size):
        page_batch = page_ids[start : start + batch_size]
        with tags(project_tag):
            futures = [
                _submit_html_page_task(
                    project_id=project_id,
                    url_id=url_id,
                    pipeline_run_id=resolved_pipeline_run_id,
                )
                for url_id in page_batch
            ]
        batch_results = [future.result() for future in futures]
        results.extend(batch_results)
        if any(result.get("provider_halted") is True for result in batch_results):
            for url_id in page_ids[start + len(page_batch) :]:
                results.append(
                    _waiting_result(
                        url_id=url_id,
                        error="LLM provider unavailable; HTML evaluation was not attempted",
                        provider="gemini",
                        provider_halted=True,
                    )
                )
            break

    logger.info("Finished page-level GEO evaluation with %s pages", len(results))
    return results


def _summary_to_dict(summary: EvaluationSummary) -> dict[str, object]:
    return {
        "evaluation_run_id": str(summary.evaluation_run_id),
        "url_id": str(summary.url_id),
        "status": summary.status,
        "final_score": summary.final_score,
        "scored_criteria": summary.scored_criteria,
        "provider": summary.provider,
        "model": summary.model,
        "input_tokens": summary.input_tokens,
        "output_tokens": summary.output_tokens,
        "total_tokens": summary.total_tokens,
        "estimated_cost": str(summary.estimated_cost)
        if summary.estimated_cost is not None
        else None,
        "provider_halted": summary.provider_halted,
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


def _resolve_html_llm_page_batch_size(value: int | None) -> int:
    if value is None:
        value = int(
            os.getenv("HTML_LLM_PAGE_BATCH_SIZE", str(DEFAULT_HTML_LLM_PAGE_BATCH_SIZE))
        )
    if value <= 0:
        raise ValueError("html_llm_page_batch_size must be greater than zero")
    return value


def _submit_html_page_task(**kwargs: Any) -> Any:
    """Submit in Prefect while keeping flow.fn tests deterministic."""
    try:
        return evaluate_single_html_page_task.submit(**kwargs)
    except RuntimeError:
        return _ImmediateTaskResult(evaluate_single_html_page_task.fn(**kwargs))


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


def _uuid_or_none(value: UUID | str | None) -> UUID | None:
    return UUID(value) if isinstance(value, str) else value


if __name__ == "__main__":
    raise SystemExit(
        "Run page_level_geo_evaluation_flow(project_id=...) from Prefect or the API admin endpoint."
    )
