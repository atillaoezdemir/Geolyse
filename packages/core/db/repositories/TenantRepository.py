from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.Tenant import Tenant
from packages.core.db.repositories.BaseRepository import BaseRepository


class TenantRepository(BaseRepository[Tenant]):
    """
    TENANT-SPECIFIC REPOSITORY.

    Responsibilities:
    - Lookup tenants by id
    - Lookup tenants by slug
    - List all tenants
    - Create tenants
    - Delete tenants
    """

    @staticmethod
    def find_by_id(session: Session, entity_id: UUID) -> Tenant | None:
        stmt: Select[tuple[Tenant]] = select(Tenant).where(Tenant.id == entity_id)
        return session.scalar(stmt)

    @staticmethod
    def find_by_slug(session: Session, slug: str) -> Tenant | None:
        stmt: Select[tuple[Tenant]] = select(Tenant).where(Tenant.slug == slug)
        return session.scalar(stmt)

    @staticmethod
    def find_all(session: Session) -> list[Tenant]:
        stmt: Select[tuple[Tenant]] = select(Tenant)
        return list(session.scalars(stmt).all())

    @staticmethod
    def exists_by_slug(session: Session, slug: str) -> bool:
        stmt: Select[tuple[UUID]] = select(Tenant.id).where(Tenant.slug == slug)
        return session.scalar(stmt) is not None

    @staticmethod
    def create(
        session: Session,
        name: str,
        slug: str,
        company_name: str | None = None,
        first_name: str | None = None,
        last_name: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        website_url: str | None = None,
        street: str | None = None,
        house_number: str | None = None,
        postal_code: str | None = None,
        city: str | None = None,
        state: str | None = None,
        country: str | None = "Germany",
        language: str | None = "de",
        industry: str | None = None,
        business_category: str | None = None,
        commit: bool = True,
    ) -> Tenant:
        tenant = Tenant(
            name=name,
            slug=slug,
            company_name=company_name,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            website_url=website_url,
            street=street,
            house_number=house_number,
            postal_code=postal_code,
            city=city,
            state=state,
            country=country,
            language=language,
            industry=industry,
            business_category=business_category,
        )

        session.add(tenant)

        if commit:
            session.commit()
            session.refresh(tenant)

        return tenant

    @staticmethod
    def delete_by_id(
        session: Session,
        tenant_id: UUID,
        commit: bool = True,
    ) -> bool:
        tenant = TenantRepository.find_by_id(
            session=session,
            entity_id=tenant_id,
        )

        if tenant is None:
            return False

        session.delete(tenant)

        if commit:
            session.commit()

        return True