from datetime import datetime
from typing import Self
from urllib.parse import urlparse

from pydantic import BaseModel, Field, validator

from packages.core.db.models.Project import Project, ProjectStatus


class _ProjectWritableDto(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    website_url: str | None = None
    sitemap_url: str | None = None
    status: ProjectStatus | None = None
    keywords: list[str] | None = None
    data_sources: list[dict[str, object]] | None = None
    include_url_prefixes: list[str] | None = None
    exclude_url_prefixes: list[str] | None = None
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

    @validator("keywords", "include_url_prefixes", "exclude_url_prefixes", each_item=True)
    def validate_string_list_values(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("list values must not be blank")
        return value


class ProjectCreateDto(_ProjectWritableDto):
    name: str = Field(min_length=1, max_length=255)
    website_url: str
    sitemap_url: str | None = ""
    status: ProjectStatus = ProjectStatus.ACTIVE
    keywords: list[str] = Field(default_factory=list)
    data_sources: list[dict[str, object]] = Field(default_factory=list)
    include_url_prefixes: list[str] = Field(default_factory=list)
    exclude_url_prefixes: list[str] = Field(default_factory=list)


class ProjectUpdateDto(_ProjectWritableDto):
    pass


class ProjectResponseDto(BaseModel):
    id: str
    name: str
    domain: str
    base_url: str
    website_url: str
    sitemap_url: str
    keywords: list[str]
    data_sources: list[dict[str, object]]
    include_url_prefixes: list[str] = Field(default_factory=list)
    exclude_url_prefixes: list[str] = Field(default_factory=list)
    scan_interval_minutes: int | None
    last_scan_at: datetime | None
    status: ProjectStatus

    @classmethod
    def to_dto(cls, project: Project) -> Self:
        return cls(
            id=str(project.id), name=project.name, domain=project.domain,
            base_url=project.base_url, website_url=project.website_url,
            sitemap_url=project.sitemap_url, keywords=project.keywords or [],
            data_sources=project.data_sources or [],
            include_url_prefixes=project.include_url_prefixes or [],
            exclude_url_prefixes=project.exclude_url_prefixes or [],
            scan_interval_minutes=project.scan_interval_minutes,
            last_scan_at=project.last_scan_at, status=project.status,
        )

    @classmethod
    def to_dto_list(cls, projects: list[Project]) -> list[Self]:
        return [cls.to_dto(project) for project in projects]


class ProjectUrlFiltersUpdateDto(BaseModel):
    include_url_prefixes: list[str] = Field(default_factory=list)
    exclude_url_prefixes: list[str] = Field(default_factory=list)
