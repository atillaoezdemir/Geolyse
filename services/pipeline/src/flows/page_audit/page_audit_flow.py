from __future__ import annotations

from uuid import UUID

from prefect import flow, get_run_logger, task

from infra.db.session import get_session

from .auditor import PageAuditSummary, audit_project_pages


@task(name="audit-project-pages")
def audit_project_pages_task(
    project_id: UUID,
    limit: int | None = None,
    force: bool = False,
    url_ids: list[UUID] | None = None,
    pipeline_run_id: UUID | None = None,
) -> list[dict[str, object]]:
    with get_session() as session:
        summaries = audit_project_pages(
            session=session,
            project_id=project_id,
            limit=limit,
            force=force,
            url_ids=url_ids,
            pipeline_run_id=pipeline_run_id,
        )
        return [_summary_to_dict(summary) for summary in summaries]


@flow(name="page-audit-flow")
async def page_audit_flow(
    project_id: UUID,
    limit: int | None = None,
    force: bool = False,
    url_ids: list[UUID] | None = None,
    pipeline_run_id: UUID | str | None = None,
) -> list[dict[str, object]]:
    logger = get_run_logger()
    logger.info("Starting rule-based page audit for project_id=%s", project_id)
    summaries = audit_project_pages_task(
        project_id=project_id,
        limit=limit,
        force=force,
        url_ids=url_ids,
        pipeline_run_id=UUID(pipeline_run_id)
        if isinstance(pipeline_run_id, str)
        else pipeline_run_id,
    )
    logger.info("Finished rule-based page audit with %s audited pages", len(summaries))
    return summaries


def _summary_to_dict(summary: PageAuditSummary) -> dict[str, object]:
    return {
        "audit_run_id": str(summary.audit_run_id),
        "url_id": str(summary.url_id),
        "status": summary.status,
        "signal_count": summary.signal_count,
        "missing_count": summary.missing_count,
    }


if __name__ == "__main__":
    raise SystemExit("Run page_audit_flow(project_id=...) from Prefect or the pipeline flow.")
