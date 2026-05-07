from datetime import datetime
from typing import List, Optional
from uuid import UUID

from sqlalchemy import select, Select
from sqlalchemy.orm import Session

from packages.core.db.models.Project import ProjectStatus
from packages.core.db.models.URL import URL
from packages.core.db.repositories.BaseRepository import BaseRepository


class URLRepository(BaseRepository[URL]):
    """
    URL-SPECIFIC REPOSITORY EXTENDING BASE CRUD OPERATIONS.

    This repository contains domain-specific queries for the URL entity.
    It should only include data-access logic (no business logic).

    Responsibilities:
    - Upsert URLs
    - Filter by status
    - Query URLs for crawling
    """

    @staticmethod
    def find_by_id(session: Session, entity_id: UUID) -> Optional[URL]:
        stmt: Select[tuple[URL]] = select(URL).where(URL.id == entity_id)
        return session.scalar(stmt)

    @staticmethod
    def find_all(session: Session) -> List[URL]:
        stmt: Select[tuple[URL]] = select(URL)
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_url(session: Session, url: str) -> Optional[URL]:
        stmt: Select[tuple[URL]] = select(URL).where(URL.url == url)
        return session.scalar(stmt)

    @staticmethod
    def find_pending_urls(session: Session, limit: int = 20) -> List[URL]:
        stmt: Select[tuple[URL]] = select(URL).where(URL.status == "pending").limit(limit)
        return list(session.scalars(stmt).all())

    @staticmethod
    def mark_processing(session: Session, url_obj: URL) -> None:
        url_obj.status = "processing"
        url_obj.updated_at = datetime.now()
        session.commit()

    @staticmethod
    def mark_done(session: Session, url_obj: URL) -> None:
        url_obj.status = "done"
        url_obj.last_crawled = datetime.now()
        url_obj.updated_at = datetime.now()
        session.commit()

    @staticmethod
    def mark_failed(session: Session, url_obj: URL, error: str) -> None:
        url_obj.status = "failed"
        url_obj.error = error
        url_obj.retry_count = url_obj.retry_count + 1
        url_obj.updated_at = datetime.now()
        session.commit()

    @staticmethod
    def upsert(session: Session, url: str, lastmod: Optional[datetime] = None) -> URL:
        """
        Insert or update a URL. Note: This method commits the transaction.
        In a proper architecture, this should be handled at the service layer.
        """
        obj = URLRepository.find_by_url(session, url)

        if obj is None:
            obj = URL(
                url=url,
                lastmod=lastmod,
                status="pending",
                updated_at=datetime.now(),
            )
            session.add(obj)
            # Note: Committing here violates the repository pattern
            # This should be moved to service layer
            session.commit()
            session.refresh(obj)
            return obj

        if lastmod and obj.lastmod != lastmod:
            obj.lastmod = lastmod
            obj.status = ProjectStatus.ACTIVE
            obj.updated_at = datetime.now()
            session.commit()
            session.refresh(obj)
            return obj

        return obj