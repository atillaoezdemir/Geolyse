from datetime import datetime
from typing import Literal, Self
from urllib.parse import urlparse

from pydantic import BaseModel, Field, validator

from packages.core.crawl_config import (
    DEFAULT_CONCURRENCY_LIMIT,
    DEFAULT_MAX_DEPTH,
    DEFAULT_MAX_PDFS,
    DEFAULT_MAX_PDFS_PER_PAGE,
    DEFAULT_MAX_URLS,
    DEFAULT_REQUEST_TIMEOUT_SECONDS,
    DEFAULT_RETRY_COUNT,
    normalize_allowed_host,
    normalize_path_prefix,
)
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.ProjectUrlScopeRule import ProjectUrlScopeRule, ProjectUrlScopeRuleType
from packages.core.pipeline_runs import PipelineRunStatus


class _ProjectWritableDto(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    website_url: str | None = None
    sitemap_url: str | None = None
    status: ProjectStatus | None = None
    keywords: list[str] | None = None
    data_sources: list[dict[str, object]] | None = None
    allowed_hosts: list[str] | None = None
    include_path_prefixes: list[str] | None = None
    exclude_path_prefixes: list[str] | None = None
    max_urls: int | None = Field(default=None, ge=1, le=100_000)
    max_depth: int | None = Field(default=None, ge=0, le=100)
    max_pdfs: int | None = Field(default=None, ge=0, le=10_000)
    max_pdfs_per_page: int | None = Field(default=None, ge=0, le=1_000)
    respect_robots_txt: bool | None = None
    request_timeout: int | None = Field(default=None, ge=1, le=120)
    retry_count: int | None = Field(default=None, ge=0, le=10)
    concurrency_limit: int | None = Field(default=None, ge=1, le=100)
    scan_interval_minutes: int | None = Field(default=None, ge=0)

    @validator("name")
    def strip_name(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("name must not be blank")
        return value

    @validator("website_url", "sitemap_url")
    def validate_http_url(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if not value:
            return ""
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("URL must use HTTP or HTTPS and include a hostname")
        return value

    @validator("keywords", each_item=True)
    def validate_string_list_values(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("list values must not be blank")
        return value

    @validator("allowed_hosts", each_item=True)
    def validate_allowed_hosts(cls, value: str) -> str:
        return normalize_allowed_host(value)

    @validator("include_path_prefixes", "exclude_path_prefixes", each_item=True)
    def validate_path_prefixes(cls, value: str) -> str:
        return normalize_path_prefix(value)


class ProjectCreateDto(_ProjectWritableDto):
    name: str = Field(min_length=1, max_length=255)
    website_url: str
    sitemap_url: str | None = ""
    status: ProjectStatus = ProjectStatus.ACTIVE
    keywords: list[str] = Field(default_factory=list)
    data_sources: list[dict[str, object]] = Field(default_factory=list)
    allowed_hosts: list[str] | None = None
    include_path_prefixes: list[str] = Field(default_factory=lambda: ["/"])
    exclude_path_prefixes: list[str] = Field(default_factory=list)
    max_urls: int = Field(default=DEFAULT_MAX_URLS, ge=1, le=100_000)
    max_depth: int = Field(default=DEFAULT_MAX_DEPTH, ge=0, le=100)
    max_pdfs: int = Field(default=DEFAULT_MAX_PDFS, ge=0, le=10_000)
    max_pdfs_per_page: int = Field(default=DEFAULT_MAX_PDFS_PER_PAGE, ge=0, le=1_000)
    worker_limit: int = Field(default=20, ge=1, le=100_000)
    ai_limit: int = Field(default=20, ge=1, le=100)
    respect_robots_txt: bool = True
    request_timeout: int = Field(default=DEFAULT_REQUEST_TIMEOUT_SECONDS, ge=1, le=120)
    retry_count: int = Field(default=DEFAULT_RETRY_COUNT, ge=0, le=10)
    concurrency_limit: int = Field(default=DEFAULT_CONCURRENCY_LIMIT, ge=1, le=100)


class ProjectUpdateDto(_ProjectWritableDto):
    pass


class ProjectResponseDto(BaseModel):
    id: str
    created_at: datetime
    name: str
    domain: str
    base_url: str
    website_url: str
    sitemap_url: str
    keywords: list[str]
    data_sources: list[dict[str, object]]
    allowed_hosts: list[str] = Field(default_factory=list)
    include_path_prefixes: list[str] = Field(default_factory=lambda: ["/"])
    exclude_path_prefixes: list[str] = Field(default_factory=list)
    max_urls: int
    max_depth: int
    max_pdfs: int
    max_pdfs_per_page: int
    worker_limit: int
    ai_limit: int
    respect_robots_txt: bool
    request_timeout: int
    retry_count: int
    concurrency_limit: int
    scan_interval_minutes: int | None
    last_scan_at: datetime | None
    status: ProjectStatus

    @classmethod
    def to_dto(cls, project: Project, last_scan_at: datetime | None = None) -> Self:
        effective_last_scan = last_scan_at if last_scan_at is not None else project.last_scan_at
        return cls(
            id=str(project.id), created_at=project.created_at, name=project.name, domain=project.domain,
            base_url=project.base_url, website_url=project.website_url,
            sitemap_url=project.sitemap_url, keywords=project.keywords or [],
            data_sources=project.data_sources or [],
            allowed_hosts=project.allowed_hosts or [project.domain],
            include_path_prefixes=project.include_path_prefixes or ["/"],
            exclude_path_prefixes=project.exclude_path_prefixes or [],
            max_urls=project.max_urls or DEFAULT_MAX_URLS,
            max_depth=project.max_depth if project.max_depth is not None else DEFAULT_MAX_DEPTH,
            max_pdfs=project.max_pdfs if project.max_pdfs is not None else DEFAULT_MAX_PDFS,
            max_pdfs_per_page=(
                project.max_pdfs_per_page
                if project.max_pdfs_per_page is not None
                else DEFAULT_MAX_PDFS_PER_PAGE
            ),
            worker_limit=project.worker_limit or 20,
            ai_limit=project.ai_limit or 20,
            respect_robots_txt=(
                project.respect_robots_txt if project.respect_robots_txt is not None else True
            ),
            request_timeout=project.request_timeout or DEFAULT_REQUEST_TIMEOUT_SECONDS,
            retry_count=(
                project.retry_count if project.retry_count is not None else DEFAULT_RETRY_COUNT
            ),
            concurrency_limit=project.concurrency_limit or DEFAULT_CONCURRENCY_LIMIT,
            scan_interval_minutes=project.scan_interval_minutes,
            last_scan_at=effective_last_scan, status=project.status,
        )

    @classmethod
    def to_dto_list(cls, projects: list[Project]) -> list[Self]:
        return [cls.to_dto(project) for project in projects]


class ProjectUrlCountsDto(BaseModel):
    total: int
    pending: int
    processing: int
    done: int
    failed: int


class ProjectPdfCountsDto(BaseModel):
    total: int
    parsed: int
    failed: int


class ProjectEvaluationCountsDto(BaseModel):
    evaluated_pages: int


class ProjectLatestRunDto(BaseModel):
    id: str
    status: PipelineRunStatus
    current_stage: str | None
    created_at: datetime
    started_at: datetime | None
    completed_at: datetime | None
    urls_discovered: int
    urls_processed: int
    pdfs_discovered: int
    pdfs_parsed: int
    pages_sent_to_llm: int
    error_count: int
    provider: str | None
    model: str | None


class ProjectAnalysisSummaryDto(BaseModel):
    project: ProjectResponseDto
    urls: ProjectUrlCountsDto
    pdfs: ProjectPdfCountsDto
    evaluations: ProjectEvaluationCountsDto
    last_crawled_at: datetime | None
    last_pdf_fetched_at: datetime | None
    latest_run: ProjectLatestRunDto | None


class ProjectCrawlConfigUpdateDto(BaseModel):
    allowed_hosts: list[str] = Field(min_items=1)
    include_path_prefixes: list[str] = Field(default_factory=lambda: ["/"])
    exclude_path_prefixes: list[str] = Field(default_factory=list)
    max_urls: int = Field(ge=1, le=100_000)
    max_depth: int = Field(ge=0, le=100)
    max_pdfs: int = Field(ge=0, le=10_000)
    max_pdfs_per_page: int = Field(ge=0, le=1_000)
    worker_limit: int = Field(ge=1, le=100_000)
    ai_limit: int = Field(ge=1, le=100)
    respect_robots_txt: bool
    request_timeout: int = Field(ge=1, le=120)
    retry_count: int = Field(ge=0, le=10)
    concurrency_limit: int = Field(ge=1, le=100)

    _validate_hosts = validator("allowed_hosts", each_item=True, allow_reuse=True)(
        normalize_allowed_host
    )
    _validate_paths = validator(
        "include_path_prefixes", "exclude_path_prefixes", each_item=True, allow_reuse=True
    )(normalize_path_prefix)


class ProjectUrlScopeRuleDto(BaseModel):
    id: str
    url: str
    rule_type: ProjectUrlScopeRuleType
    created_at: datetime

    @classmethod
    def from_model(cls, rule: ProjectUrlScopeRule) -> Self:
        return cls(id=str(rule.id), url=rule.url, rule_type=rule.rule_type, created_at=rule.created_at)


class ProjectUrlScopeDto(BaseModel):
    rules: list[ProjectUrlScopeRuleDto]


class ProjectUrlScopeAddDto(BaseModel):
    url: str
    mode: Literal["now", "queue"] = "queue"

    @validator("url")
    def validate_url(cls, value: str) -> str:
        parsed = urlparse(value.strip())
        if parsed.scheme not in {"http", "https"} or not parsed.hostname:
            raise ValueError("URL must use HTTP or HTTPS and include a hostname")
        return value.strip()


class ProjectUrlScopeMutationDto(BaseModel):
    scope: ProjectUrlScopeDto
    pipeline_run_id: str | None = None
