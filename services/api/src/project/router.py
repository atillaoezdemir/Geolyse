from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from services.api.src.common.dependencies import get_db_session
from services.api.src.common.error_models import ErrorResponseDto
from services.api.src.project.schemas import (
    ProjectCreateRequestDto,
    ProjectResponseDto,
)
from services.api.src.project.services import ProjectService


router = APIRouter(
    prefix="/projects",
    tags=["Projects"],
)


@router.get(
    "",
    response_model=list[ProjectResponseDto],
    summary="Get all projects",
    description="Returns all projects across all tenants.",
)
def get_projects(
    session: Session = Depends(get_db_session),
) -> list[ProjectResponseDto]:
    return ProjectService.get_all_projects(session)


@router.get(
    "/{project_id}",
    response_model=ProjectResponseDto,
    summary="Get project by ID",
    description="Returns a single project by its UUID.",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponseDto,
            "description": "Project not found",
        },
    },
)
def get_project(
    project_id: UUID,
    session: Session = Depends(get_db_session),
) -> ProjectResponseDto:
    project: ProjectResponseDto | None = ProjectService.get_project_by_id(
        session=session,
        project_id=project_id,
    )

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    return project


@router.get(
    "/tenant/{tenant_id}",
    response_model=list[ProjectResponseDto],
    summary="Get projects by tenant",
    description="Returns all projects for a specific tenant.",
)
def get_projects_by_tenant(
    tenant_id: UUID,
    session: Session = Depends(get_db_session),
) -> list[ProjectResponseDto]:
    return ProjectService.get_projects_by_tenant(
        session=session,
        tenant_id=tenant_id,
    )


@router.post(
    "",
    response_model=ProjectResponseDto,
    status_code=status.HTTP_201_CREATED,
    summary="Create project",
    description="Creates a new project for a tenant.",
    responses={
        status.HTTP_409_CONFLICT: {
            "model": ErrorResponseDto,
            "description": "Project already exists",
        },
    },
)
def create_project(
    request: ProjectCreateRequestDto,
    session: Session = Depends(get_db_session),
) -> ProjectResponseDto:
    try:
        return ProjectService.create_project(
            session=session,
            request=request,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc