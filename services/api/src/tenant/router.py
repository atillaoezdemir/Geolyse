from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from services.api.src.common.dependencies import get_db_session
from services.api.src.common.error_models import ErrorResponseDto
from services.api.src.tenant.schemas import (
    TenantCreateRequestDto,
    TenantDeleteResponseDto,
    TenantResponseDto,
)
from services.api.src.tenant.services import TenantService


router = APIRouter(
    prefix="/tenants",
    tags=["Tenants"],
)


@router.get(
    "",
    response_model=list[TenantResponseDto],
    summary="Get all tenants",
)
def get_tenants(
    session: Session = Depends(get_db_session),
) -> list[TenantResponseDto]:
    return TenantService.get_all_tenants(session)


@router.get(
    "/{tenant_id}",
    response_model=TenantResponseDto,
    summary="Get tenant by ID",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponseDto,
            "description": "Tenant not found",
        },
    },
)
def get_tenant(
    tenant_id: UUID,
    session: Session = Depends(get_db_session),
) -> TenantResponseDto:
    tenant: TenantResponseDto | None = TenantService.get_tenant_by_id(
        session=session,
        tenant_id=tenant_id,
    )

    if tenant is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found",
        )

    return tenant


@router.post(
    "",
    response_model=TenantResponseDto,
    status_code=status.HTTP_201_CREATED,
    summary="Create tenant",
    responses={
        status.HTTP_409_CONFLICT: {
            "model": ErrorResponseDto,
            "description": "Tenant already exists",
        },
    },
)
def create_tenant(
    request: TenantCreateRequestDto,
    session: Session = Depends(get_db_session),
) -> TenantResponseDto:
    try:
        return TenantService.create_tenant(
            session=session,
            request=request,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


@router.delete(
    "/{tenant_id}",
    response_model=TenantDeleteResponseDto,
    status_code=status.HTTP_200_OK,
    summary="Delete tenant by ID",
    description="Deletes a tenant and all related projects/URLs if cascade delete is configured.",
    responses={
        status.HTTP_404_NOT_FOUND: {
            "model": ErrorResponseDto,
            "description": "Tenant not found",
        },
    },
)
def delete_tenant(
    tenant_id: UUID,
    session: Session = Depends(get_db_session),
) -> TenantDeleteResponseDto:
    result: TenantDeleteResponseDto | None = TenantService.delete_tenant(
        session=session,
        tenant_id=tenant_id,
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tenant not found",
        )

    return result