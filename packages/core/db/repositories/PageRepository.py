from __future__ import annotations

from types import SimpleNamespace
from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.Page import Page
from packages.core.db.models.PageSnapshot import PageSnapshot
from packages.core.db.repositories.BaseRepository import BaseRepository


class PageRepository(BaseRepository[Page]):
    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> Page | None:
        stmt: Select[tuple[Page]] = select(Page).where(
            Page.id == entity_id,
        )
        return session.scalar(stmt)

    @staticmethod
    def find_by_run_and_url(
        session: Session,
        run_id: UUID,
        url: str,
    ) -> Page | None:
        stmt: Select[tuple[Page]] = (
            select(Page)
            .where(Page.run_id == run_id)
            .where(Page.url == url.strip())
            .limit(1)
        )
        return session.scalar(stmt)

    @staticmethod
    def create(
        session: Session,
        run_id: UUID,
        url: str,
        status_code: int | None = None,
        content_type: str | None = None,
    ) -> Page:
        page = Page(
            id=uuid4(),
            run_id=run_id,
            url=url.strip(),
            status_code=status_code,
            content_type=content_type.strip() if content_type else None,
        )
        session.add(page)
        return page

    @staticmethod
    def find_previews_by_run_id(
        session: Session,
        run_id: UUID,
    ) -> list[SimpleNamespace]:
        stmt: Select[tuple[str, str | None, str | None]] = (
            select(
                Page.url.label("url"),
                PageSnapshot.h1.label("h1"),
                PageSnapshot.first_500_words.label("first_500_words"),
            )
            .join(PageSnapshot, PageSnapshot.page_id == Page.id)
            .where(Page.run_id == run_id)
            .order_by(Page.created_at.asc())
        )

        rows = session.execute(stmt).all()

        return [
            SimpleNamespace(
                url=row.url,
                h1=row.h1,
                first_500_words=row.first_500_words,
            )
            for row in rows
        ]
