from uuid import UUID

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from packages.core.db.models.URL import URLStatus
from services.api.src.common.dependencies import get_db_session
from services.api.src.url.schemas import URLCreateRequestDto, URLResponseDto
from services.api.src.url.services import URLService


router = APIRouter(
    prefix="/urls",
    tags=["URLs"],
)


@router.get(
    "/project/{project_id}",
    response_model=list[URLResponseDto],
    summary="Get URLs by project",
)
def get_urls_by_project(
    project_id: UUID,
    limit: int | None = Query(default=None, ge=1, le=500),
    session: Session = Depends(get_db_session),
) -> list[URLResponseDto]:
    return URLService.get_urls_by_project(
        session=session,
        project_id=project_id,
        limit=limit,
    )


@router.get(
    "/project/{project_id}/pending",
    response_model=list[URLResponseDto],
    summary="Get pending URLs by project",
)
def get_pending_urls(
    project_id: UUID,
    limit: int = Query(default=20, ge=1, le=500),
    session: Session = Depends(get_db_session),
) -> list[URLResponseDto]:
    return URLService.get_pending_urls(
        session=session,
        project_id=project_id,
        limit=limit,
    )


@router.get(
    "/project/{project_id}/status/{url_status}",
    response_model=list[URLResponseDto],
    summary="Get URLs by status",
)
def get_urls_by_status(
    project_id: UUID,
    url_status: URLStatus,
    limit: int | None = Query(default=None, ge=1, le=500),
    session: Session = Depends(get_db_session),
) -> list[URLResponseDto]:
    return URLService.get_urls_by_status(
        session=session,
        project_id=project_id,
        url_status=url_status,
        limit=limit,
    )


@router.post(
    "",
    response_model=URLResponseDto,
    status_code=status.HTTP_201_CREATED,
    summary="Create or update URL",
)
def upsert_url(
    request: URLCreateRequestDto,
    session: Session = Depends(get_db_session),
) -> URLResponseDto:
    return URLService.upsert_url(
        session=session,
        request=request,
    )