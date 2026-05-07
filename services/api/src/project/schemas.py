from datetime import datetime
from typing import List, Self

from pydantic import BaseModel

from packages.core.db.models.Project import Project, ProjectStatus


class ProjectResponseDto(BaseModel):
    id: str
    name: str
    email: str
    website_url: str
    keywords: List[str]
    data_sources: List[dict]
    scan_interval_minutes: int | None
    last_scan_at: datetime | None
    status: ProjectStatus

    @classmethod
    def to_dto(cls, project: Project) -> Self:
        return cls(
            id=str(project.id),
            name=project.name,
            email=project.email,
            website_url=project.website_url,
            keywords=project.keywords or [],
            data_sources=project.data_sources or [],
            scan_interval_minutes=project.scan_interval_minutes,
            last_scan_at=project.last_scan_at,
            status=project.status,
        )

    @classmethod
    def to_dto_list(cls, projects: List[Project]) -> List[Self]:
        return [cls.to_dto(p) for p in projects]
