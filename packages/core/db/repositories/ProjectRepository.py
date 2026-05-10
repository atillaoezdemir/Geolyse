from datetime import datetime, timedelta
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.repositories.BaseRepository import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    """
    PROJECT-SPECIFIC REPOSITORY.

    A project belongs to one tenant and represents one website.

    Responsibilities:
    - Lookup projects by id
    - Lookup projects by tenant/domain
    - List projects by tenant
    - Filter active projects
    - Find projects due for scan
    """

    @staticmethod
    def find_by_id(session: Session, entity_id: UUID) -> Project | None:
        stmt: Select[tuple[Project]] = select(Project).where(Project.id == entity_id)
        return session.scalar(stmt)

    @staticmethod
    def find_all(session: Session) -> list[Project]:
        stmt: Select[tuple[Project]] = select(Project)
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_all_by_tenant(
        session: Session,
        tenant_id: UUID,
    ) -> list[Project]:
        stmt: Select[tuple[Project]] = select(Project).where(Project.tenant_id == tenant_id)
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_tenant_and_domain(
        session: Session,
        tenant_id: UUID,
        domain: str,
    ) -> Project | None:
        stmt: Select[tuple[Project]] = (
            select(Project)
            .where(Project.tenant_id == tenant_id)
            .where(Project.domain == domain)
        )
        return session.scalar(stmt)

    @staticmethod
    def find_by_tenant_and_name(
        session: Session,
        tenant_id: UUID,
        name: str,
    ) -> Project | None:
        stmt: Select[tuple[Project]] = (
            select(Project)
            .where(Project.tenant_id == tenant_id)
            .where(Project.name == name)
        )
        return session.scalar(stmt)

    @staticmethod
    def find_active_projects(session: Session) -> list[Project]:
        stmt: Select[tuple[Project]] = select(Project).where(
            Project.status == ProjectStatus.ACTIVE,
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_active_projects_by_tenant(
        session: Session,
        tenant_id: UUID,
    ) -> list[Project]:
        stmt: Select[tuple[Project]] = select(Project).where(
            Project.tenant_id == tenant_id,
            Project.status == ProjectStatus.ACTIVE,
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_status(
        session: Session,
        status: ProjectStatus,
    ) -> list[Project]:
        stmt: Select[tuple[Project]] = select(Project).where(Project.status == status)
        return list(session.scalars(stmt).all())

    @staticmethod
    def exists_by_tenant_and_domain(
        session: Session,
        tenant_id: UUID,
        domain: str,
    ) -> bool:
        stmt: Select[tuple[UUID]] = (
            select(Project.id)
            .where(Project.tenant_id == tenant_id)
            .where(Project.domain == domain)
        )
        return session.scalar(stmt) is not None

    @staticmethod
    def find_projects_due_for_scan(
        session: Session,
        now: datetime,
    ) -> list[Project]:
        """
        Returns active projects that should be scanned.

        A project is due when:
        - it is active
        - scan_interval_minutes is set
        - last_scan_at is null, or last_scan_at + interval <= now
        """
        active_projects = ProjectRepository.find_active_projects(session)

        due_projects: list[Project] = []

        for project in active_projects:
            if project.scan_interval_minutes is None:
                continue

            if project.last_scan_at is None:
                due_projects.append(project)
                continue

            next_scan_at = project.last_scan_at + timedelta(
                minutes=project.scan_interval_minutes,
            )

            if next_scan_at <= now:
                due_projects.append(project)

        return due_projects

    @staticmethod
    def create(
        session: Session,
        tenant_id: UUID,
        name: str,
        domain: str,
        base_url: str,
        sitemap_url: str,
        website_url: str,
        keywords: list[str] | None = None,
        data_sources: list[dict] | None = None,
        scan_interval_minutes: int | None = None,
        commit: bool = True,
    ) -> Project:
        project = Project(
            tenant_id=tenant_id,
            name=name,
            domain=domain,
            base_url=base_url,
            sitemap_url=sitemap_url,
            website_url=website_url,
            keywords=keywords or [],
            data_sources=data_sources or [],
            scan_interval_minutes=scan_interval_minutes,
            status=ProjectStatus.ACTIVE,
        )

        session.add(project)

        if commit:
            session.commit()
            session.refresh(project)

        return project