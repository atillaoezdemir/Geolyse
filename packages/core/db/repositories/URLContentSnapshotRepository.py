from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session, load_only

from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from packages.core.db.repositories.BaseRepository import BaseRepository


class URLContentSnapshotRepository(BaseRepository[URLContentSnapshot]):
    @staticmethod
    def find_latest_by_url_id(
        session: Session,
        url_id: UUID,
    ) -> URLContentSnapshot | None:
        stmt: Select[tuple[URLContentSnapshot]] = (
            select(URLContentSnapshot)
            .where(URLContentSnapshot.url_id == url_id)
            .order_by(
                URLContentSnapshot.fetched_at.desc().nullslast(),
                URLContentSnapshot.created_at.desc(),
            )
            .limit(1)
        )
        return session.scalar(stmt)

    @staticmethod
    def find_latest_by_url_ids(
        session: Session,
        url_ids: list[UUID],
        *,
        load_content: bool = True,
    ) -> dict[UUID, URLContentSnapshot]:
        if not url_ids:
            return {}
        stmt = (
            select(URLContentSnapshot)
            .where(URLContentSnapshot.url_id.in_(url_ids))
            .order_by(
                URLContentSnapshot.url_id,
                URLContentSnapshot.fetched_at.desc().nullslast(),
                URLContentSnapshot.created_at.desc(),
            )
        )
        if not load_content:
            stmt = stmt.options(
                load_only(
                    URLContentSnapshot.id,
                    URLContentSnapshot.url_id,
                    URLContentSnapshot.h1,
                    URLContentSnapshot.title,
                    URLContentSnapshot.fetched_at,
                    URLContentSnapshot.created_at,
                )
            )
        rows = session.scalars(stmt).all()
        latest: dict[UUID, URLContentSnapshot] = {}
        for snapshot in rows:
            latest.setdefault(snapshot.url_id, snapshot)
        return latest

    @staticmethod
    def find_latest_ids_by_url_ids(
        session: Session,
        url_ids: list[UUID],
    ) -> dict[UUID, UUID]:
        """Latest snapshot id per URL, without loading the stored HTML."""
        if not url_ids:
            return {}
        rows = session.execute(
            select(URLContentSnapshot.url_id, URLContentSnapshot.id)
            .where(URLContentSnapshot.url_id.in_(url_ids))
            .order_by(
                URLContentSnapshot.url_id,
                URLContentSnapshot.fetched_at.desc().nullslast(),
                URLContentSnapshot.created_at.desc(),
            )
        ).all()
        latest: dict[UUID, UUID] = {}
        for url_id, snapshot_id in rows:
            latest.setdefault(url_id, snapshot_id)
        return latest

    @staticmethod
    def find_by_ids(
        session: Session,
        snapshot_ids: list[UUID],
    ) -> dict[UUID, URLContentSnapshot]:
        if not snapshot_ids:
            return {}
        rows = session.scalars(
            select(URLContentSnapshot).where(URLContentSnapshot.id.in_(snapshot_ids))
        ).all()
        return {snapshot.id: snapshot for snapshot in rows}

    @staticmethod
    def create_if_changed(
        session: Session,
        *,
        url_id: UUID,
        raw_html: str,
        text_content: str,
        h1: str | None,
        title: str | None,
        source_hash: str,
        final_url: str,
        status_code: int,
        content_type: str | None,
        content_length: int,
        etag: str | None,
        last_modified: str | None,
        fetched_at: datetime,
        extractor_version: str,
    ) -> tuple[URLContentSnapshot, bool]:
        existing = session.scalar(
            select(URLContentSnapshot)
            .where(URLContentSnapshot.url_id == url_id)
            .where(URLContentSnapshot.source_hash == source_hash)
            .limit(1)
        )
        if existing is not None:
            return existing, False

        snapshot = URLContentSnapshot(
            id=uuid4(),
            url_id=url_id,
            raw_html=raw_html,
            text_content=text_content,
            h1=h1.strip() if h1 else None,
            title=title.strip() if title else None,
            source_hash=source_hash,
            final_url=final_url,
            status_code=status_code,
            content_type=content_type,
            content_length=content_length,
            etag=etag,
            last_modified=last_modified,
            fetched_at=fetched_at,
            extractor_version=extractor_version,
            is_complete=True,
        )
        session.add(snapshot)
        return snapshot, True


def content_preview(text_content: str | None, limit: int = 500) -> str | None:
    if not text_content:
        return None
    words = text_content.split()
    preview = " ".join(words[:limit]).strip()
    return preview or None
