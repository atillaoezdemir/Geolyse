from __future__ import annotations

from uuid import UUID

from prefect import flow, get_run_logger, task

from infra.db.session import get_session
from .client import GeminiClient
from .evaluator import EvaluationSummary, evaluate_project_pages


@task(name="evaluate-project-pages-with-llm")
def evaluate_project_pages_task(
    project_id: UUID,
    limit: int = 20,
    force: bool = False,
    url_ids: list[UUID] | None = None,
) -> list[dict[str, object]]:
    client = GeminiClient()
    with get_session() as session:
        summaries = evaluate_project_pages(
            session=session,
            project_id=project_id,
            client=client,
            limit=limit,
            force=force,
            url_ids=url_ids,
        )
        return [_summary_to_dict(summary) for summary in summaries]


@flow(name="page-level-geo-evaluation-flow")
async def page_level_geo_evaluation_flow(
    project_id: UUID,
    limit: int = 20,
    force: bool = False,
    url_ids: list[UUID] | None = None,
) -> list[dict[str, object]]:
    logger = get_run_logger()
    logger.info("Starting page-level GEO evaluation for project_id=%s", project_id)
    summaries = evaluate_project_pages_task(
        project_id=project_id,
        limit=limit,
        force=force,
        url_ids=url_ids,
    )
    logger.info("Finished page-level GEO evaluation with %s pages", len(summaries))
    return summaries


def _summary_to_dict(summary: EvaluationSummary) -> dict[str, object]:
    return {
        "evaluation_run_id": str(summary.evaluation_run_id),
        "url_id": str(summary.url_id),
        "status": summary.status,
        "final_score": summary.final_score,
        "scored_criteria": summary.scored_criteria,
    }


if __name__ == "__main__":
    raise SystemExit(
        "Run page_level_geo_evaluation_flow(project_id=...) from Prefect or the API admin endpoint."
    )
