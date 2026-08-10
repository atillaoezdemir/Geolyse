from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.repositories.BaseRepository import BaseRepository


class ProjectRepository(BaseRepository[Project]):
    """
    Project-specific repository.

    This repository contains project-scoped data access logic.
    Tenant support was removed; projects are identified directly by domain.
    """

    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> Project | None:
        stmt: Select[tuple[Project]] = select(Project).where(
            Project.id == entity_id,
        )
        return session.scalar(stmt)

    @staticmethod
    def find_all(session: Session) -> list[Project]:
        stmt: Select[tuple[Project]] = select(Project)
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_domain(
        session: Session,
        domain: str,
    ) -> Project | None:
        stmt: Select[tuple[Project]] = (
            select(Project)
            .where(Project.domain == domain)
            .limit(1)
        )
        return session.scalar(stmt)

    @staticmethod
    def find_by_name(
        session: Session,
        name: str,
    ) -> Project | None:
        stmt: Select[tuple[Project]] = (
            select(Project)
            .where(Project.name == name)
            .limit(1)
        )
        return session.scalar(stmt)

    @staticmethod
    def find_active_projects(session: Session) -> list[Project]:
        stmt: Select[tuple[Project]] = select(Project).where(
            Project.status == ProjectStatus.ACTIVE,
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_status(
        session: Session,
        status: ProjectStatus,
    ) -> list[Project]:
        stmt: Select[tuple[Project]] = select(Project).where(
            Project.status == status,
        )
        return list(session.scalars(stmt).all())

    @staticmethod
    def exists_by_domain(
        session: Session,
        domain: str,
    ) -> bool:
        stmt: Select[tuple[UUID]] = (
            select(Project.id)
            .where(Project.domain == domain)
            .limit(1)
        )
        return session.scalar(stmt) is not None

    @staticmethod
    def find_projects_due_for_scan(
        session: Session,
        now: datetime | None = None,
    ) -> list[Project]:
        reference_time = now or datetime.now(timezone.utc)
        active_projects = ProjectRepository.find_active_projects(session=session)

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

            if next_scan_at <= reference_time:
                due_projects.append(project)

        return due_projects

    @staticmethod
    def create(
        session: Session,
        name: str,
        domain: str,
        base_url: str,
        sitemap_url: str | None = None,
        website_url: str | None = None,
        keywords: list[str] | None = None,
        data_sources: list[dict[str, Any]] | None = None,
        include_url_prefixes: list[str] | None = None,
        exclude_url_prefixes: list[str] | None = None,
        scan_interval_minutes: int | None = None,
    ) -> Project:
        project = Project(
            id=uuid4(),
            name=name,
            domain=domain,
            base_url=base_url,
            sitemap_url=sitemap_url or "",
            website_url=website_url or base_url,
            keywords=keywords or [],
            data_sources=data_sources or [],
            include_url_prefixes=include_url_prefixes or [],
            exclude_url_prefixes=exclude_url_prefixes or [],
            scan_interval_minutes=scan_interval_minutes,
            status=ProjectStatus.ACTIVE,
        )

        session.add(project)

        return project

    @staticmethod
    def get_or_create_by_domain(
        session: Session,
        name: str,
        domain: str,
        base_url: str,
        sitemap_url: str | None = None,
        website_url: str | None = None,
        keywords: list[str] | None = None,
        data_sources: list[dict[str, Any]] | None = None,
        include_url_prefixes: list[str] | None = None,
        exclude_url_prefixes: list[str] | None = None,
        scan_interval_minutes: int | None = None,
    ) -> Project:
        project = ProjectRepository.find_by_domain(
            session=session,
            domain=domain,
        )

        if project is not None:
            return project

        return ProjectRepository.create(
            session=session,
            name=name,
            domain=domain,
            base_url=base_url,
            sitemap_url=sitemap_url,
            website_url=website_url,
            keywords=keywords,
            data_sources=data_sources,
            include_url_prefixes=include_url_prefixes,
            exclude_url_prefixes=exclude_url_prefixes,
            scan_interval_minutes=scan_interval_minutes,
        )

    @staticmethod
    def get_or_create_thws_project(
        session: Session,
    ) -> Project:
        return ProjectRepository.get_or_create_by_domain(
            session=session,
            name="THWS",
            domain="www.thws.de",
            base_url="https://www.thws.de",
            sitemap_url="",
            website_url="https://www.thws.de",
        )

    @staticmethod
    def update_url_prefix_filters(
        session: Session,
        project_id: UUID,
        include_url_prefixes: list[str],
        exclude_url_prefixes: list[str],
    ) -> Project | None:
        project = ProjectRepository.find_by_id(
            session=session,
            entity_id=project_id,
        )

        if project is None:
            return None

        project.include_url_prefixes = include_url_prefixes
        project.exclude_url_prefixes = exclude_url_prefixes

        return project

    @staticmethod
    def update(session: Session, project: Project, values: dict[str, Any]) -> Project:
        for field_name, value in values.items():
            setattr(project, field_name, value)
        return project

    @staticmethod
    def delete(session: Session, project: Project) -> None:
        session.delete(project)
