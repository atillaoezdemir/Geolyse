from __future__ import annotations

from datetime import datetime
from typing import Any
from urllib.parse import urlparse, urlunparse
from uuid import UUID

from sqlalchemy import distinct, func, select

from infra.db.session import get_session
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfDocument import PdfDocument, PdfDocumentStatus
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.URL import URL
from packages.core.db.models.ProjectUrlScopeRule import ProjectUrlScopeRuleType
from packages.core.crawl_config import ProjectCrawlConfig
from packages.core.db.repositories.ProjectUrlScopeRuleRepository import ProjectUrlScopeRuleRepository
from packages.core.db.repositories.URLRepository import URLRepository, _normalize_url_for_storage
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.PdfDocumentRepository import PdfDocumentRepository
from services.api.src.project.schemas import (
    ProjectAnalysisSummaryDto,
    ProjectCreateDto,
    ProjectEvaluationCountsDto,
    ProjectLatestRunDto,
    ProjectPdfCountsDto,
    ProjectResponseDto,
    ProjectUpdateDto,
    ProjectCrawlConfigUpdateDto,
    ProjectUrlCountsDto,
    ProjectUrlScopeAddDto,
    ProjectUrlScopeDto,
    ProjectUrlScopeMutationDto,
    ProjectUrlScopeRuleDto,
)
from services.api.src.pipelines.schemas import PipelineRunCreateRequestDto
from services.api.src.pipelines.services import trigger_pipeline_run


class DuplicateProjectError(ValueError):
    pass


class ProjectIdentityChangeError(ValueError):
    pass


class ProjectUrlScopeError(ValueError):
    pass


def get_all_projects() -> list[ProjectResponseDto]:
    with get_session() as session:
        projects = ProjectRepository.find_all(session)
        project_ids = [project.id for project in projects]
        latest_scans: dict[UUID, datetime] = {}
        if project_ids:
            run_rows = session.execute(
                select(
                    PipelineRun.project_id,
                    func.max(
                        func.coalesce(
                            PipelineRun.completed_at,
                            PipelineRun.started_at,
                            PipelineRun.created_at,
                        )
                    ),
                )
                .where(PipelineRun.project_id.in_(project_ids))
                .group_by(PipelineRun.project_id)
            ).all()
            for p_id, run_at in run_rows:
                if p_id and run_at:
                    latest_scans[p_id] = run_at

            crawl_rows = session.execute(
                select(URL.project_id, func.max(URL.last_crawled))
                .where(URL.project_id.in_(project_ids))
                .where(URL.last_crawled.is_not(None))
                .group_by(URL.project_id)
            ).all()
            for p_id, crawled_at in crawl_rows:
                if p_id and crawled_at:
                    current = latest_scans.get(p_id)
                    if not current or crawled_at > current:
                        latest_scans[p_id] = crawled_at

        return [
            ProjectResponseDto.to_dto(
                project,
                last_scan_at=project.last_scan_at or latest_scans.get(project.id),
            )
            for project in projects
        ]


def get_project_by_id(project_id: UUID) -> ProjectResponseDto | None:
    with get_session() as session:
        project = ProjectRepository.find_by_id(session, project_id)
        if not project:
            return None
        last_scan = project.last_scan_at
        if not last_scan:
            last_run = session.scalar(
                select(
                    func.max(
                        func.coalesce(
                            PipelineRun.completed_at,
                            PipelineRun.started_at,
                            PipelineRun.created_at,
                        )
                    )
                ).where(PipelineRun.project_id == project_id)
            )
            last_crawl = session.scalar(
                select(func.max(URL.last_crawled)).where(URL.project_id == project_id)
            )
            candidates = [c for c in [last_run, last_crawl] if c is not None]
            if candidates:
                last_scan = max(candidates)
        return ProjectResponseDto.to_dto(project, last_scan_at=last_scan)


def get_project_analysis_summary(project_id: UUID) -> ProjectAnalysisSummaryDto | None:
    with get_session() as session:
        project = ProjectRepository.find_by_id(session, project_id)
        if project is None:
            return None

        url_rows = session.execute(
            select(URL.status, func.count(URL.id))
            .where(URL.project_id == project_id)
            .group_by(URL.status)
        ).all()
        url_counts = {"pending": 0, "processing": 0, "done": 0, "failed": 0}
        for url_status, count in url_rows:
            key = getattr(url_status, "value", str(url_status))
            if key in url_counts:
                url_counts[key] = int(count)

        pdf_total = session.scalar(
            select(func.count(PdfDocument.id))
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
        ) or 0
        pdf_parsed = session.scalar(
            select(func.count(distinct(PdfContentSnapshot.pdf_document_id)))
            .join(PdfDocument, PdfDocument.id == PdfContentSnapshot.pdf_document_id)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
        ) or 0
        pdf_failed = session.scalar(
            select(func.count(PdfDocument.id))
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
            .where(PdfDocument.status == PdfDocumentStatus.FAILED)
        ) or 0
        evaluated_pages = session.scalar(
            select(func.count(distinct(LLMPageEvaluationRun.url_id)))
            .where(LLMPageEvaluationRun.project_id == project_id)
            .where(LLMPageEvaluationRun.status.in_(["completed", "partial"]))
        ) or 0
        latest_run = session.scalar(
            select(PipelineRun)
            .where(PipelineRun.project_id == project_id)
            .order_by(PipelineRun.created_at.desc())
            .limit(1)
        )
        return ProjectAnalysisSummaryDto(
            project=ProjectResponseDto.to_dto(project),
            urls=ProjectUrlCountsDto(total=sum(url_counts.values()), **url_counts),
            pdfs=ProjectPdfCountsDto(total=int(pdf_total), parsed=int(pdf_parsed), failed=int(pdf_failed)),
            evaluations=ProjectEvaluationCountsDto(evaluated_pages=int(evaluated_pages)),
            last_crawled_at=session.scalar(select(func.max(URL.last_crawled)).where(URL.project_id == project_id)),
            last_pdf_fetched_at=session.scalar(select(func.max(PdfContentSnapshot.fetched_at)).join(PdfDocument, PdfDocument.id == PdfContentSnapshot.pdf_document_id).where(PdfDocument.project_id == project_id).where(PdfDocument.is_within_project_limit.is_(True))),
            latest_run=_latest_run_to_dto(latest_run),
        )


def get_project_url_scope(project_id: UUID) -> ProjectUrlScopeDto | None:
    with get_session() as session:
        if ProjectRepository.find_by_id(session, project_id) is None:
            return None
        return ProjectUrlScopeDto(rules=[ProjectUrlScopeRuleDto.from_model(rule) for rule in ProjectUrlScopeRuleRepository.find_by_project(session, project_id)])


def add_project_url_scope_url(project_id: UUID, payload: ProjectUrlScopeAddDto) -> ProjectUrlScopeMutationDto:
    with get_session() as session:
        project = ProjectRepository.find_by_id(session, project_id)
        if project is None:
            raise ProjectUrlScopeError("Project not found")
        normalized_url = _normalize_url_for_storage(payload.url)
        hostname = (urlparse(normalized_url).hostname or "").lower()
        crawl_config = ProjectCrawlConfig.from_project(project)
        if not normalized_url or hostname not in set(crawl_config.allowed_hosts):
            raise ProjectUrlScopeError("URL must belong to one of the project's allowed hosts")
        ProjectUrlScopeRuleRepository.upsert(session, project_id, normalized_url, ProjectUrlScopeRuleType.INCLUDE)
        url_obj = URLRepository.upsert(session, project_id, normalized_url, force_pending=True)
        url_id = url_obj.id
        scope = ProjectUrlScopeDto(rules=[ProjectUrlScopeRuleDto.from_model(rule) for rule in ProjectUrlScopeRuleRepository.find_by_project(session, project_id)])
    pipeline_run_id: str | None = None
    if payload.mode == "now":
        triggered = trigger_pipeline_run("project-analysis", PipelineRunCreateRequestDto(project_id=project_id, url_ids=[url_id], targeted_url_ids=[url_id]))
        pipeline_run_id = triggered.id
    return ProjectUrlScopeMutationDto(scope=scope, pipeline_run_id=pipeline_run_id)


def remove_project_url(project_id: UUID, url_id: UUID) -> ProjectUrlScopeMutationDto:
    with get_session() as session:
        url_obj = URLRepository.find_by_id(session, url_id)
        if url_obj is None or url_obj.project_id != project_id:
            raise ProjectUrlScopeError("URL not found")
        ProjectUrlScopeRuleRepository.upsert(session, project_id, url_obj.url, ProjectUrlScopeRuleType.EXCLUDE)
        session.delete(url_obj)
        session.flush()
        scope = ProjectUrlScopeDto(rules=[ProjectUrlScopeRuleDto.from_model(rule) for rule in ProjectUrlScopeRuleRepository.find_by_project(session, project_id)])
        return ProjectUrlScopeMutationDto(scope=scope)


def exclude_project_url(project_id: UUID, url_id: UUID) -> ProjectUrlScopeMutationDto:
    """Exclude a URL from future crawling without deleting the URL or its findings."""
    with get_session() as session:
        url_obj = URLRepository.find_by_id(session, url_id)
        if url_obj is None or url_obj.project_id != project_id:
            raise ProjectUrlScopeError("URL not found")
        ProjectUrlScopeRuleRepository.upsert(session, project_id, url_obj.url, ProjectUrlScopeRuleType.EXCLUDE)
        scope = ProjectUrlScopeDto(
            rules=[
                ProjectUrlScopeRuleDto.from_model(rule)
                for rule in ProjectUrlScopeRuleRepository.find_by_project(session, project_id)
            ]
        )
        return ProjectUrlScopeMutationDto(scope=scope)


def restore_project_url_exclusion(project_id: UUID, rule_id: UUID) -> ProjectUrlScopeMutationDto:
    with get_session() as session:
        rule = next((item for item in ProjectUrlScopeRuleRepository.find_by_project(session, project_id) if item.id == rule_id), None)
        if rule is None or rule.rule_type != ProjectUrlScopeRuleType.EXCLUDE:
            raise ProjectUrlScopeError("Excluded URL rule not found")
        session.delete(rule)
        session.flush()
        return ProjectUrlScopeMutationDto(scope=ProjectUrlScopeDto(rules=[ProjectUrlScopeRuleDto.from_model(item) for item in ProjectUrlScopeRuleRepository.find_by_project(session, project_id)]))

def _latest_run_to_dto(pipeline_run: PipelineRun | None) -> ProjectLatestRunDto | None:
    if pipeline_run is None:
        return None
    return ProjectLatestRunDto(
        id=str(pipeline_run.id),
        status=pipeline_run.status,
        current_stage=pipeline_run.current_stage,
        created_at=pipeline_run.created_at,
        started_at=pipeline_run.started_at,
        completed_at=pipeline_run.completed_at,
        urls_discovered=pipeline_run.urls_discovered,
        urls_processed=pipeline_run.urls_processed,
        pdfs_discovered=pipeline_run.pdfs_discovered,
        pdfs_parsed=pipeline_run.pdfs_parsed,
        pages_sent_to_llm=pipeline_run.pages_sent_to_llm,
        error_count=pipeline_run.error_count,
        provider=pipeline_run.provider,
        model=pipeline_run.model,
    )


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
            worker_limit=payload.worker_limit,
            ai_limit=payload.ai_limit,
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
        if "max_pdfs" in values:
            PdfDocumentRepository.enforce_project_limit(
                session,
                project_id=project.id,
                max_pdfs=project.max_pdfs,
            )
        session.flush()
        return ProjectResponseDto.to_dto(project)


def delete_project(project_id: UUID) -> bool:
    with get_session() as session:
        project = ProjectRepository.find_by_id(session, project_id)
        if project is None:
            return False

        from sqlalchemy import delete
        from packages.core.db.models.BenchmarkClusterProject import BenchmarkClusterProject

        session.execute(
            delete(BenchmarkClusterProject).where(BenchmarkClusterProject.project_id == project_id)
        )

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
        if project is not None:
            PdfDocumentRepository.enforce_project_limit(
                session,
                project_id=project.id,
                max_pdfs=project.max_pdfs,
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
    statements = (
        select(URL.id).where(URL.project_id == project_id),
        select(PdfDocument.id).where(PdfDocument.project_id == project_id),
        select(PipelineRun.id).where(PipelineRun.project_id == project_id),
        select(LLMPageEvaluationRun.id).where(LLMPageEvaluationRun.project_id == project_id),
    )
    return any(
        session.scalar(statement.limit(1)) is not None
        for statement in statements
    )
