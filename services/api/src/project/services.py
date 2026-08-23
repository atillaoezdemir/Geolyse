from __future__ import annotations

from typing import Any
from urllib.parse import urlparse, urlunparse
from uuid import UUID

from sqlalchemy import select

from infra.db.session import get_session
from packages.core.db.models.CrawlRun import CrawlRun
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.PdfDocument import PdfDocument
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.URL import URL
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from services.api.src.project.schemas import (
    ProjectCreateDto,
    ProjectResponseDto,
    ProjectUpdateDto,
    ProjectCrawlConfigUpdateDto,
)


class DuplicateProjectError(ValueError):
    pass


class ProjectIdentityChangeError(ValueError):
    pass


def get_all_projects() -> list[ProjectResponseDto]:
    with get_session() as session:
        projects = ProjectRepository.find_all(session)
    return ProjectResponseDto.to_dto_list(projects)


def get_project_by_id(project_id: UUID) -> ProjectResponseDto | None:
    with get_session() as session:
        project = ProjectRepository.find_by_id(session, project_id)
    return ProjectResponseDto.to_dto(project) if project else None


def create_project(payload: ProjectCreateDto) -> ProjectResponseDto:
    website_url, domain, base_url = _normalize_website_url(payload.website_url)
    sitemap_url = _normalize_optional_url(payload.sitemap_url)

    with get_session() as session:
        if ProjectRepository.exists_by_domain(session, domain):
            raise DuplicateProjectError("A project for this domain already exists")
        project = ProjectRepository.create(
            session=session,
            name=payload.name,
            domain=domain,
            base_url=base_url,
            website_url=website_url,
            sitemap_url=sitemap_url,
            keywords=payload.keywords,
            data_sources=payload.data_sources,
            allowed_hosts=payload.allowed_hosts or [domain],
            include_path_prefixes=payload.include_path_prefixes,
            exclude_path_prefixes=payload.exclude_path_prefixes,
            max_urls=payload.max_urls,
            max_depth=payload.max_depth,
            max_pdfs=payload.max_pdfs,
            max_pdfs_per_page=payload.max_pdfs_per_page,
            respect_robots_txt=payload.respect_robots_txt,
            request_timeout=payload.request_timeout,
            retry_count=payload.retry_count,
            concurrency_limit=payload.concurrency_limit,
            scan_interval_minutes=payload.scan_interval_minutes,
        )
        project.status = payload.status
        session.flush()
        return ProjectResponseDto.to_dto(project)


def update_project(project_id: UUID, payload: ProjectUpdateDto) -> ProjectResponseDto | None:
    values = payload.dict(exclude_unset=True)
    with get_session() as session:
        project = ProjectRepository.find_by_id(session, project_id)
        if project is None:
            return None

        if "website_url" in values:
            website_url, domain, base_url = _normalize_website_url(values["website_url"])
            if domain != project.domain:
                if _has_dependent_data(session, project.id):
                    raise ProjectIdentityChangeError(
                        "Website URL cannot be changed after analysis data exists"
                    )
                existing = ProjectRepository.find_by_domain(session, domain)
                if existing is not None and existing.id != project.id:
                    raise DuplicateProjectError("A project for this domain already exists")
            values.update(website_url=website_url, domain=domain, base_url=base_url)
            if "allowed_hosts" not in values and project.allowed_hosts == [project.domain]:
                values["allowed_hosts"] = [domain]

        if "sitemap_url" in values:
            values["sitemap_url"] = _normalize_optional_url(values["sitemap_url"])

        ProjectRepository.update(session, project, values)
        session.flush()
        return ProjectResponseDto.to_dto(project)


def delete_project(project_id: UUID) -> bool:
    with get_session() as session:
        project = ProjectRepository.find_by_id(session, project_id)
        if project is None:
            return False
        ProjectRepository.delete(session, project)
        session.flush()
    return True


def update_project_crawl_config(
    project_id: UUID,
    payload: ProjectCrawlConfigUpdateDto,
) -> ProjectResponseDto | None:
    with get_session() as session:
        project = ProjectRepository.update_crawl_config(
            session=session,
            project_id=project_id,
            values=payload.dict(),
        )
    return ProjectResponseDto.to_dto(project) if project else None


def _normalize_website_url(value: str) -> tuple[str, str, str]:
    parsed = urlparse(value.strip())
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("website_url must be a valid HTTP or HTTPS URL")
    domain = parsed.hostname.lower()
    website_url = urlunparse((parsed.scheme, parsed.netloc, parsed.path or "/", "", parsed.query, ""))
    base_url = urlunparse((parsed.scheme, parsed.netloc, "", "", "", ""))
    return website_url, domain, base_url


def _normalize_optional_url(value: str | None) -> str:
    if not value:
        return ""
    normalized, _, _ = _normalize_website_url(value)
    return normalized


def _has_dependent_data(session: Any, project_id: UUID) -> bool:
    models = (URL, PdfDocument, CrawlRun, PipelineRun, LLMPageEvaluationRun)
    return any(
        session.scalar(select(model.id).where(model.project_id == project_id).limit(1)) is not None
        for model in models
    )
