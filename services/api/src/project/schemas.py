from datetime import datetime
from typing import Self

from pydantic import BaseModel, Field

from packages.core.db.models.Project import Project, ProjectStatus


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
            id=str(project.id),
            name=project.name,
            domain=project.domain,
            base_url=project.base_url,
            website_url=project.website_url,
            sitemap_url=project.sitemap_url,
            keywords=project.keywords or [],
            data_sources=project.data_sources or [],
            include_url_prefixes=project.include_url_prefixes or [],
            exclude_url_prefixes=project.exclude_url_prefixes or [],
            scan_interval_minutes=project.scan_interval_minutes,
            last_scan_at=project.last_scan_at,
            status=project.status,
        )

    @classmethod
    def to_dto_list(cls, projects: list[Project]) -> list[Self]:
        return [cls.to_dto(p) for p in projects]


class ProjectUrlFiltersUpdateDto(BaseModel):
    include_url_prefixes: list[str] = Field(default_factory=list)
    exclude_url_prefixes: list[str] = Field(default_factory=list)
