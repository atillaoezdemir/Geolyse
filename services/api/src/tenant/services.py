from uuid import UUID

from sqlalchemy.orm import Session

from packages.core.db.models.Tenant import Tenant
from packages.core.db.repositories.TenantRepository import TenantRepository
from services.api.src.tenant.schemas import (
    TenantCreateRequestDto,
    TenantDeleteResponseDto,
    TenantResponseDto,
)


class TenantService:
    @staticmethod
    def get_all_tenants(session: Session) -> list[TenantResponseDto]:
        tenants: list[Tenant] = TenantRepository.find_all(session)
        return [TenantResponseDto.from_entity(tenant) for tenant in tenants]

    @staticmethod
    def get_tenant_by_id(
        session: Session,
        tenant_id: UUID,
    ) -> TenantResponseDto | None:
        tenant: Tenant | None = TenantRepository.find_by_id(session, tenant_id)

        if tenant is None:
            return None

        return TenantResponseDto.from_entity(tenant)

    @staticmethod
    def create_tenant(
        session: Session,
        request: TenantCreateRequestDto,
    ) -> TenantResponseDto:
        if TenantRepository.exists_by_slug(session, request.slug):
            raise ValueError("Tenant with this slug already exists")

        tenant: Tenant = TenantRepository.create(
            session=session,
            name=request.name,
            slug=request.slug,
            company_name=request.company_name,
            first_name=request.first_name,
            last_name=request.last_name,
            email=request.email,
            phone=request.phone,
            website_url=request.website_url,
            street=request.street,
            house_number=request.house_number,
            postal_code=request.postal_code,
            city=request.city,
            state=request.state,
            country=request.country,
            language=request.language,
            industry=request.industry,
            business_category=request.business_category,
        )

        return TenantResponseDto.from_entity(tenant)

    @staticmethod
    def delete_tenant(
        session: Session,
        tenant_id: UUID,
    ) -> TenantDeleteResponseDto | None:
        deleted = TenantRepository.delete_by_id(
            session=session,
            tenant_id=tenant_id,
        )

        if not deleted:
            return None

        return TenantDeleteResponseDto(
            id=tenant_id,
            deleted=True,
        )