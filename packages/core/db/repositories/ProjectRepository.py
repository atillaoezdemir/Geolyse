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
        allowed_hosts: list[str] | None = None,
        include_path_prefixes: list[str] | None = None,
        exclude_path_prefixes: list[str] | None = None,
        max_urls: int = 200,
        max_depth: int = 4,
        max_pdfs: int = 10,
        max_pdfs_per_page: int = 3,
        worker_limit: int = 20,
        ai_limit: int = 20,
        respect_robots_txt: bool = True,
        request_timeout: int = 10,
        retry_count: int = 2,
        concurrency_limit: int = 5,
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
            allowed_hosts=allowed_hosts or [domain],
            include_path_prefixes=include_path_prefixes or ["/"],
            exclude_path_prefixes=exclude_path_prefixes or [],
            max_urls=max_urls,
            max_depth=max_depth,
            max_pdfs=max_pdfs,
            max_pdfs_per_page=max_pdfs_per_page,
            worker_limit=worker_limit,
            ai_limit=ai_limit,
            respect_robots_txt=respect_robots_txt,
            request_timeout=request_timeout,
            retry_count=retry_count,
            concurrency_limit=concurrency_limit,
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
        allowed_hosts: list[str] | None = None,
        include_path_prefixes: list[str] | None = None,
        exclude_path_prefixes: list[str] | None = None,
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
            allowed_hosts=allowed_hosts,
            include_path_prefixes=include_path_prefixes,
            exclude_path_prefixes=exclude_path_prefixes,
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
    def update_crawl_config(
        session: Session,
        project_id: UUID,
        values: dict[str, Any],
    ) -> Project | None:
        project = ProjectRepository.find_by_id(
            session=session,
            entity_id=project_id,
        )

        if project is None:
            return None

        for field_name, value in values.items():
            setattr(project, field_name, value)

        return project

    @staticmethod
    def update(session: Session, project: Project, values: dict[str, Any]) -> Project:
        for field_name, value in values.items():
            setattr(project, field_name, value)
        return project

    @staticmethod
    def delete(session: Session, project: Project) -> None:
        session.delete(project)
