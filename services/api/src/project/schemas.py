from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from packages.core.db.models.Project import Project, ProjectStatus

class ProjectCreateRequestDto(BaseModel):
    tenant_id: UUID
    name: str = Field(min_length=1, examples=["THWS Website"])
    domain: str = Field(min_length=1, examples=["thws.de"])
    base_url: str = Field(min_length=1, examples=["https://www.thws.de"])
    sitemap_url: str = Field(min_length=1, examples=["https://www.thws.de/sitemap.xml"])
    website_url: str = Field(min_length=1, examples=["https://www.thws.de"])
    keywords: list[str] = Field(default_factory=list, examples=[["informatik", "studium"]])
    data_sources: list[dict[str, object]] = Field(default_factory=list)
    scan_interval_minutes: int | None = Field(default=None, examples=[1440])


class ProjectResponseDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    tenant_id: UUID
    name: str
    domain: str
    base_url: str
    sitemap_url: str
    website_url: str
    keywords: list[str]
    data_sources: list[dict[str, object]]
    scan_interval_minutes: int | None
    last_scan_at: datetime | None
    status: ProjectStatus

    @classmethod
    def from_entity(cls, project: Project) -> "ProjectResponseDto":
        return cls(
            id=project.id,
            tenant_id=project.tenant_id,
            name=project.name,
            domain=project.domain,
            base_url=project.base_url,
            sitemap_url=project.sitemap_url,
            website_url=project.website_url,
            keywords=project.keywords or [],
            data_sources=project.data_sources or [],
            scan_interval_minutes=project.scan_interval_minutes,
            last_scan_at=project.last_scan_at,
            status=project.status,
        )