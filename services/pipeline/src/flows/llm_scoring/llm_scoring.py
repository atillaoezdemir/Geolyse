from __future__ import annotations

from uuid import UUID

from prefect import flow, get_run_logger, task

from infra.db.session import get_session
from .client import GeminiClient, LLMConfigurationError
from .evaluator import EvaluationSummary, evaluate_project_pages


@task(name="evaluate-project-pages-with-llm")
def evaluate_project_pages_task(
    project_id: UUID,
    limit: int = 20,
    force: bool = False,
    url_ids: list[UUID] | None = None,
    pipeline_run_id: UUID | None = None,
) -> list[dict[str, object]] | dict[str, object]:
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
        return {
            "skipped": True,
            "skip_reason": str(exc),
            "page_count": 0,
            "provider": "gemini",
        }

    with get_session() as session:
        summaries = evaluate_project_pages(
            session=session,
            project_id=project_id,
            client=client,
            limit=limit,
            force=force,
            url_ids=url_ids,
            pipeline_run_id=pipeline_run_id,
        )
        return [_summary_to_dict(summary) for summary in summaries]


@flow(name="page-level-geo-evaluation-flow")
async def page_level_geo_evaluation_flow(
    project_id: UUID,
    limit: int = 20,
    force: bool = False,
    url_ids: list[UUID] | None = None,
    pipeline_run_id: UUID | str | None = None,
) -> list[dict[str, object]] | dict[str, object]:
    logger = get_run_logger()
    logger.info("Starting page-level GEO evaluation for project_id=%s", project_id)
    summaries = evaluate_project_pages_task(
        project_id=project_id,
        limit=limit,
        force=force,
        url_ids=url_ids,
        pipeline_run_id=UUID(pipeline_run_id)
        if isinstance(pipeline_run_id, str)
        else pipeline_run_id,
    )
    if isinstance(summaries, dict) and summaries.get("skipped") is True:
        logger.warning(
            "page_level_geo_evaluation_skipped",
            extra={
                "project_id": str(project_id),
                "pipeline_run_id": str(pipeline_run_id) if pipeline_run_id else None,
                "provider": summaries.get("provider"),
                "reason": summaries.get("skip_reason"),
            },
        )
        return summaries

    logger.info("Finished page-level GEO evaluation with %s pages", len(summaries))
    return summaries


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
    }


if __name__ == "__main__":
    raise SystemExit(
        "Run page_level_geo_evaluation_flow(project_id=...) from Prefect or the API admin endpoint."
    )
