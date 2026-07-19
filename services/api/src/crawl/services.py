from __future__ import annotations

from uuid import UUID

from infra.db.session import get_session
from packages.core.db.models.CrawlRun import CrawlRunStatus
from packages.core.db.repositories.CrawlRunRepository import CrawlRunRepository
from packages.core.db.repositories.PageRepository import PageRepository
from packages.core.db.repositories.PageSnapshotRepository import PageSnapshotRepository
from services.api.src.crawl.schemas import CrawlRunPayloadDto, PagePreviewResponseDto


def save_crawler_output(payload: CrawlRunPayloadDto) -> UUID:
    with get_session() as session:
        crawl_run = CrawlRunRepository.create(
            session=session,
            project_id=_parse_uuid(payload.project_id),
            status=CrawlRunStatus(payload.status),
            started_at=payload.started_at,
            finished_at=payload.finished_at,
        )

        for page_payload in payload.pages:
            page = PageRepository.create(
                session=session,
                run_id=crawl_run.id,
                url=page_payload.url,
                status_code=page_payload.status_code,
                content_type=page_payload.content_type,
            )

            PageSnapshotRepository.create(
                session=session,
                page_id=page.id,
                h1=page_payload.snapshot.h1,
                text_content=page_payload.snapshot.text_content,
                first_500_words=page_payload.snapshot.first_500_words,
            )

        return crawl_run.id


def get_page_previews_by_run_id(
    run_id: str,
) -> list[PagePreviewResponseDto] | None:
    run_uuid = UUID(run_id)

    with get_session() as session:
        if CrawlRunRepository.find_by_id(session=session, entity_id=run_uuid) is None:
            return None

        rows = PageRepository.find_previews_by_run_id(
            session=session,
            run_id=run_uuid,
        )

    return [PagePreviewResponseDto.from_row(row) for row in rows]


def _parse_uuid(value: str | None) -> UUID | None:
    if value is None:
        return None

    return UUID(value)
