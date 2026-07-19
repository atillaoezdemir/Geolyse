from __future__ import annotations

from datetime import datetime
from typing import Any, Self

from pydantic import BaseModel


class CrawlRunSnapshotPayloadDto(BaseModel):
    h1: str | None = None
    text_content: str | None = None
    first_500_words: str | None = None


class CrawlRunPagePayloadDto(BaseModel):
    url: str
    status_code: int | None = None
    content_type: str | None = None
    snapshot: CrawlRunSnapshotPayloadDto


class CrawlRunPayloadDto(BaseModel):
    status: str
    started_at: datetime | None = None
    finished_at: datetime | None = None
    project_id: str | None = None
    pages: list[CrawlRunPagePayloadDto]


class PagePreviewResponseDto(BaseModel):
    url: str
    h1: str | None
    first_500_words: str | None

    @classmethod
    def from_row(cls, row: Any) -> Self:
        return cls(
            url=row.url,
            h1=row.h1,
            first_500_words=row.first_500_words,
        )
