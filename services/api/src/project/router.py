from uuid import UUID

from fastapi import APIRouter, HTTPException, Response, status

from services.api.src.project.schemas import (
    ProjectAnalysisSummaryDto,
    ProjectCreateDto,
    ProjectResponseDto,
    ProjectUpdateDto,
    ProjectCrawlConfigUpdateDto,
    ProjectUrlScopeAddDto, ProjectUrlScopeDto, ProjectUrlScopeMutationDto,
)
from services.api.src.project.services import (
    DuplicateProjectError,
    ProjectIdentityChangeError,
    create_project,
    delete_project,
    get_all_projects,
    get_project_analysis_summary,
    get_project_by_id,
    update_project,
    update_project_crawl_config,
    get_project_url_scope, add_project_url_scope_url, exclude_project_url, remove_project_url, restore_project_url_exclusion, ProjectUrlScopeError,
)

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("/", response_model=list[ProjectResponseDto])
def get_projects() -> list[ProjectResponseDto]:
    return get_all_projects()


@router.post("/", response_model=ProjectResponseDto, status_code=status.HTTP_201_CREATED)
def post_project(payload: ProjectCreateDto) -> ProjectResponseDto:
    try:
        return create_project(payload)
    except (DuplicateProjectError, ValueError) as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT if isinstance(exc, DuplicateProjectError) else 422, detail=str(exc)) from exc


@router.get("/{project_id}", response_model=ProjectResponseDto)
def get_project(project_id: UUID) -> ProjectResponseDto:
    project = get_project_by_id(project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("/{project_id}/analysis-summary", response_model=ProjectAnalysisSummaryDto)
def get_project_analysis(project_id: UUID) -> ProjectAnalysisSummaryDto:
    summary = get_project_analysis_summary(project_id)
    if summary is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return summary


@router.patch("/{project_id}", response_model=ProjectResponseDto)
def patch_project(project_id: UUID, payload: ProjectUpdateDto) -> ProjectResponseDto:
    try:
        project = update_project(project_id, payload)
    except (DuplicateProjectError, ProjectIdentityChangeError) as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT, response_class=Response)
def delete_project_endpoint(project_id: UUID) -> Response:
    if not delete_project(project_id):
        raise HTTPException(status_code=404, detail="Project not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/{project_id}/crawl-config", response_model=ProjectResponseDto)
def put_project_crawl_config(
    project_id: UUID, payload: ProjectCrawlConfigUpdateDto
) -> ProjectResponseDto:
    project = update_project_crawl_config(project_id, payload)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("/{project_id}/url-scope", response_model=ProjectUrlScopeDto)
def get_url_scope(project_id: UUID) -> ProjectUrlScopeDto:
    scope = get_project_url_scope(project_id)
    if scope is None:
        raise HTTPException(status_code=404, detail="Project not found")
    return scope


@router.post("/{project_id}/url-scope/urls", response_model=ProjectUrlScopeMutationDto)
def add_url_scope(project_id: UUID, payload: ProjectUrlScopeAddDto) -> ProjectUrlScopeMutationDto:
    try:
        return add_project_url_scope_url(project_id, payload)
    except ProjectUrlScopeError as exc:
        raise HTTPException(status_code=404 if str(exc) == "Project not found" else 422, detail=str(exc)) from exc


@router.delete("/{project_id}/url-scope/urls/{url_id}", response_model=ProjectUrlScopeMutationDto)
def remove_url_scope(project_id: UUID, url_id: UUID) -> ProjectUrlScopeMutationDto:
    try:
        return remove_project_url(project_id, url_id)
    except ProjectUrlScopeError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{project_id}/url-scope/urls/{url_id}/exclude", response_model=ProjectUrlScopeMutationDto)
def exclude_url_scope(project_id: UUID, url_id: UUID) -> ProjectUrlScopeMutationDto:
    try:
        return exclude_project_url(project_id, url_id)
    except ProjectUrlScopeError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/{project_id}/url-scope/exclusions/{rule_id}", response_model=ProjectUrlScopeMutationDto)
def restore_url_scope(project_id: UUID, rule_id: UUID) -> ProjectUrlScopeMutationDto:
    try:
        return restore_project_url_exclusion(project_id, rule_id)
    except ProjectUrlScopeError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
