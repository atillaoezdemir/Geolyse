from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query

from services.api.src.reports.schemas import (
    ProjectScoreHistoryDto,
    ReportPageDetailDto,
    ReportPageListDto,
)
from services.api.src.reports.services import (
    get_project_score_history,
    get_project_report_page_detail,
    get_project_report_pages,
)

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get(
    "/projects/{project_id}/score-history",
    response_model=ProjectScoreHistoryDto,
    summary="Get project score history",
)
def get_score_history(project_id: str) -> ProjectScoreHistoryDto:
    history = get_project_score_history(project_id)
    if history is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return history


@router.get(
    "/projects/{project_id}/pages",
    response_model=ReportPageListDto,
    summary="Get project page report",
)
def get_report_pages(
    project_id: str,
    search: str | None = None,
    status: str | None = None,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> ReportPageListDto:
    report = get_project_report_pages(
        project_id=project_id,
        search=search,
        status=status,
        limit=limit,
        offset=offset,
    )
    if report is None:
        raise HTTPException(status_code=404, detail="Project not found")

    return report


@router.get(
    "/projects/{project_id}/pages/{page_id}",
    response_model=ReportPageDetailDto,
    summary="Get project page report detail",
)
def get_report_page_detail(
    project_id: str,
    page_id: str,
) -> ReportPageDetailDto:
    report = get_project_report_page_detail(project_id=project_id, page_id=page_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Project page not found")

    return report
