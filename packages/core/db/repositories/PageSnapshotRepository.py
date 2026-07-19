from __future__ import annotations

from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.PageSnapshot import PageSnapshot
from packages.core.db.repositories.BaseRepository import BaseRepository


class PageSnapshotRepository(BaseRepository[PageSnapshot]):
    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> PageSnapshot | None:
        stmt: Select[tuple[PageSnapshot]] = select(PageSnapshot).where(
            PageSnapshot.id == entity_id,
        )
        return session.scalar(stmt)

    @staticmethod
    def find_by_page_id(
        session: Session,
        page_id: UUID,
    ) -> PageSnapshot | None:
        stmt: Select[tuple[PageSnapshot]] = (
            select(PageSnapshot)
            .where(PageSnapshot.page_id == page_id)
            .limit(1)
        )
        return session.scalar(stmt)

    @staticmethod
    def create(
        session: Session,
        page_id: UUID,
        h1: str | None,
        text_content: str | None,
        first_500_words: str | None,
    ) -> PageSnapshot:
        snapshot = PageSnapshot(
            id=uuid4(),
            page_id=page_id,
            h1=h1.strip() if h1 else None,
            text_content=text_content.strip() if text_content else None,
            first_500_words=first_500_words.strip() if first_500_words else None,
        )
        session.add(snapshot)
        return snapshot
