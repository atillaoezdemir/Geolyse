from typing import List

from fastapi import APIRouter, HTTPException

from services.api.src.project.schemas import ProjectResponseDto, ProjectUrlFiltersUpdateDto
from services.api.src.project.services import (
    get_all_projects,
    get_project_by_id,
    update_project_url_filters,
)

router = APIRouter(prefix="/projects", tags=["Projects"])

@router.get(
    "/",
    response_model=List[ProjectResponseDto],
    summary="Get all projects",
    description="Returns a list of all projects"
)
def get_projects() -> List[ProjectResponseDto]:
    projects: List[ProjectResponseDto] = get_all_projects()
    return projects


@router.get(
    "/{project_id}",
    response_model=ProjectResponseDto,
    summary="Get project by ID",
    description="Returns a single project by its ID"
)
def get_project(project_id: str) -> ProjectResponseDto:
    project: ProjectResponseDto | None = get_project_by_id(project_id)
    if project:
        return project
    else:
        raise HTTPException(status_code=404, detail="Project not found")


@router.put(
    "/{project_id}/url-filters",
    response_model=ProjectResponseDto,
    summary="Update project URL filters",
    description="Updates include/exclude URL path prefixes used during sitemap ingestion",
)
def put_project_url_filters(
    project_id: str,
    payload: ProjectUrlFiltersUpdateDto,
) -> ProjectResponseDto:
    project = update_project_url_filters(project_id, payload)
    if project:
        return project
    raise HTTPException(status_code=404, detail="Project not found")
