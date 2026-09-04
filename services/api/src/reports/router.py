from __future__ import annotations

from fastapi import APIRouter, HTTPException, Query, Response, status
from uuid import UUID

from services.api.src.reports.schemas import (
    ReportPdfDetailDto,
    ReportPdfListDto,
    ProjectScoreHistoryDto,
    ReportPageDetailDto,
    ReportPageListDto,
    ProjectDashboardAnalyticsDto,
    WorkspaceOverviewDto,
    FormalReportCreateDto,
    FormalReportDetailDto,
    FormalReportDto,
)
from services.api.src.reports.formal_services import (
    FormalReportNotFoundError,
    FormalReportRequestError,
    FormalReportTriggerError,
    create_formal_report,
    get_formal_report,
    list_formal_reports,
)
from packages.core.db.models.FormalReport import FormalReport, FormalReportLanguage, FormalReportStatus
from services.api.src.reports.services import (
    get_project_pdf_document_detail,
    get_project_pdf_documents,
    get_project_score_history,
    get_project_report_page_detail,
    get_project_report_pages,
    get_project_dashboard_analytics,
    get_workspace_overview,
)

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post(
    "/projects/{project_id}/formal-reports",
    response_model=FormalReportDto,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Generate an immutable formal project report",
)
def post_formal_report(project_id: UUID, payload: FormalReportCreateDto) -> FormalReportDto:
    try:
        report = create_formal_report(
            project_id=project_id,
            source_pipeline_run_id=payload.source_pipeline_run_id,
            language=FormalReportLanguage(payload.language),
        )
    except FormalReportNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except FormalReportRequestError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except FormalReportTriggerError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return _formal_report_dto(project_id, report)


@router.get(
    "/projects/{project_id}/formal-reports",
    response_model=list[FormalReportDto],
    summary="List archived formal project reports",
)
def get_formal_reports(project_id: UUID) -> list[FormalReportDto]:
    try:
        return [_formal_report_dto(project_id, report) for report in list_formal_reports(project_id)]
    except FormalReportNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get(
    "/projects/{project_id}/formal-reports/{report_id}",
    response_model=FormalReportDetailDto,
    summary="View an archived formal project report",
)
def get_formal_report_detail(project_id: UUID, report_id: UUID) -> FormalReportDetailDto:
    try:
        report = get_formal_report(project_id, report_id)
    except FormalReportNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    dto = _formal_report_dto(project_id, report)
    return FormalReportDetailDto(**dto.dict(), source_snapshot=report.source_snapshot, narrative=report.narrative)


@router.get(
    "/projects/{project_id}/formal-reports/{report_id}/download",
    summary="Download an archived formal project report PDF",
)
def download_formal_report(project_id: UUID, report_id: UUID) -> Response:
    try:
        report = get_formal_report(project_id, report_id)
    except FormalReportNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if report.status.value != "completed" or not report.pdf_content or not report.file_name:
        raise HTTPException(status_code=409, detail="Formal report PDF is not ready")
    return Response(
        content=report.pdf_content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{report.file_name}"'},
    )


@router.get(
    "/projects/{project_id}/formal-reports/{report_id}/preview",
    summary="Preview an archived formal project report PDF in the browser",
)
def preview_formal_report(project_id: UUID, report_id: UUID) -> Response:
    try:
        report = get_formal_report(project_id, report_id)
    except FormalReportNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if report.status.value != "completed" or not report.pdf_content or not report.file_name:
        raise HTTPException(status_code=409, detail="Formal report PDF is not ready")
    return Response(
        content=report.pdf_content,
        media_type="application/pdf",
        headers={"Content-Disposition": f'inline; filename="{report.file_name}"'},
    )


def _formal_report_dto(project_id: UUID, report: FormalReport) -> FormalReportDto:
    url = None
    preview_url = None
    status_val = getattr(report.status, "value", report.status)
    if status_val in {FormalReportStatus.COMPLETED.value, "completed"} and (getattr(report, "pdf_sha256", None) or getattr(report, "file_name", None)):
        url = f"/reports/projects/{project_id}/formal-reports/{report.id}/download"
        preview_url = f"/reports/projects/{project_id}/formal-reports/{report.id}/preview"
    return FormalReportDto.from_model(report, download_url=url, preview_url=preview_url)


@router.get(
    "/workspace/overview",
    response_model=WorkspaceOverviewDto,
    summary="Get workspace portfolio overview",
)
def get_workspace_dashboard() -> WorkspaceOverviewDto:
    return get_workspace_overview()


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
    sort_by: str = Query("title"),
    sort_direction: str = Query("asc", pattern="^(asc|desc)$"),
) -> ReportPageListDto:
    report = get_project_report_pages(
        project_id=project_id,
        search=search,
        status=status,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
        sort_direction=sort_direction,
    )
    if report is None:
        raise HTTPException(status_code=404, detail="Project not found")

    return report


@router.get(
    "/projects/{project_id}/dashboard-analytics",
    response_model=ProjectDashboardAnalyticsDto,
    summary="Get project dashboard analytics",
)
def get_dashboard_analytics(project_id: str) -> ProjectDashboardAnalyticsDto:
    analytics = get_project_dashboard_analytics(project_id)
    if analytics is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return analytics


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


@router.get(
    "/projects/{project_id}/pdfs",
    response_model=ReportPdfListDto,
    summary="List project PDF documents",
)
def get_project_pdfs(
    project_id: str,
    search: str | None = None,
    status: str | None = None,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> ReportPdfListDto:
    report = get_project_pdf_documents(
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
    "/projects/{project_id}/pdfs/{pdf_document_id}",
    response_model=ReportPdfDetailDto,
    summary="Get a project PDF document",
)
def get_project_pdf_detail(project_id: str, pdf_document_id: str) -> ReportPdfDetailDto:
    report = get_project_pdf_document_detail(
        project_id=project_id,
        pdf_document_id=pdf_document_id,
    )
    if report is None:
        raise HTTPException(status_code=404, detail="Project PDF document not found")
    return report
