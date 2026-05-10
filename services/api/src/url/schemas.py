from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from packages.core.db.models.URL import URL, URLStatus


class URLCreateRequestDto(BaseModel):
    project_id: UUID
    url: str = Field(min_length=1, examples=["https://www.thws.de/"])
    lastmod: datetime | None = None


class URLResponseDto(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    project_id: UUID
    url: str
    lastmod: datetime | None
    last_crawled: datetime | None
    status: URLStatus
    error: str | None
    retry_count: int

    @classmethod
    def from_entity(cls, url_obj: URL) -> "URLResponseDto":
        return cls(
            id=url_obj.id,
            project_id=url_obj.project_id,
            url=url_obj.url,
            lastmod=url_obj.lastmod,
            last_crawled=url_obj.last_crawled,
            status=url_obj.status,
            error=url_obj.error,
            retry_count=url_obj.retry_count,
        )