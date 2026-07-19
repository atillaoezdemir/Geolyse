from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.CrawlRun import CrawlRun, CrawlRunStatus
from packages.core.db.repositories.BaseRepository import BaseRepository


class CrawlRunRepository(BaseRepository[CrawlRun]):
    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> CrawlRun | None:
        stmt: Select[tuple[CrawlRun]] = select(CrawlRun).where(
            CrawlRun.id == entity_id,
        )
        return session.scalar(stmt)

    @staticmethod
    def create(
        session: Session,
        status: CrawlRunStatus,
        project_id: UUID | None = None,
        started_at: datetime | None = None,
        finished_at: datetime | None = None,
    ) -> CrawlRun:
        crawl_run = CrawlRun(
            id=uuid4(),
            project_id=project_id,
            status=status,
            started_at=started_at,
            finished_at=finished_at,
        )
        session.add(crawl_run)
        return crawl_run

    @staticmethod
    def mark_completed(
        session: Session,
        crawl_run: CrawlRun,
        finished_at: datetime | None = None,
    ) -> None:
        crawl_run.status = CrawlRunStatus.COMPLETED
        crawl_run.finished_at = finished_at or _now()
        crawl_run.updated_at = _now()

    @staticmethod
    def mark_failed(
        session: Session,
        crawl_run: CrawlRun,
        finished_at: datetime | None = None,
    ) -> None:
        crawl_run.status = CrawlRunStatus.FAILED
        crawl_run.finished_at = finished_at or _now()
        crawl_run.updated_at = _now()


def _now() -> datetime:
    return datetime.now(timezone.utc)
