from datetime import datetime
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.repositories.BaseRepository import BaseRepository


class URLRepository(BaseRepository[URL]):
    """
    URL-SPECIFIC REPOSITORY EXTENDING BASE CRUD OPERATIONS.

    URLs are scoped by project. One project represents one website.

    Responsibilities:
    - Upsert URLs for a project
    - Filter URLs by project and status
    - Query URLs for crawling / classification
    """

    @staticmethod
    def find_by_id(session: Session, entity_id: UUID) -> URL | None:
        stmt: Select[tuple[URL]] = select(URL).where(URL.id == entity_id)
        return session.scalar(stmt)

    @staticmethod
    def find_all(session: Session) -> list[URL]:
        stmt: Select[tuple[URL]] = select(URL)
        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_project(
        session: Session,
        project_id: UUID,
        limit: int | None = None,
    ) -> list[URL]:
        stmt = select(URL).where(URL.project_id == project_id)

        if limit is not None:
            stmt = stmt.limit(limit)

        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_project_and_url(
        session: Session,
        project_id: UUID,
        url: str,
    ) -> URL | None:
        stmt: Select[tuple[URL]] = (
            select(URL)
            .where(URL.project_id == project_id)
            .where(URL.url == url)
        )

        return session.scalar(stmt)

    @staticmethod
    def find_pending_urls(
        session: Session,
        project_id: UUID,
        limit: int = 20,
    ) -> list[URL]:
        stmt: Select[tuple[URL]] = (
            select(URL)
            .where(URL.project_id == project_id)
            .where(URL.status == URLStatus.PENDING)
            .limit(limit)
        )

        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_status(
        session: Session,
        project_id: UUID,
        status: URLStatus,
        limit: int | None = None,
    ) -> list[URL]:
        stmt = (
            select(URL)
            .where(URL.project_id == project_id)
            .where(URL.status == status)
        )

        if limit is not None:
            stmt = stmt.limit(limit)

        return list(session.scalars(stmt).all())

    @staticmethod
    def mark_processing(
        session: Session,
        url_obj: URL,
        commit: bool = True,
    ) -> None:
        url_obj.status = URLStatus.PROCESSING
        url_obj.updated_at = datetime.now()

        if commit:
            session.commit()

    @staticmethod
    def mark_done(
        session: Session,
        url_obj: URL,
        commit: bool = True,
    ) -> None:
        url_obj.status = URLStatus.DONE
        url_obj.last_crawled = datetime.now()
        url_obj.updated_at = datetime.now()

        if commit:
            session.commit()

    @staticmethod
    def mark_failed(
        session: Session,
        url_obj: URL,
        error: str,
        commit: bool = True,
    ) -> None:
        url_obj.status = URLStatus.FAILED
        url_obj.error = error
        url_obj.retry_count += 1
        url_obj.updated_at = datetime.now()

        if commit:
            session.commit()

    @staticmethod
    def upsert(
        session: Session,
        project_id: UUID,
        url: str,
        lastmod: datetime | None = None,
        commit: bool = True,
    ) -> URL:
        """
        Insert or update a URL for a project.

        Uniqueness is project-scoped:
        - same URL can exist in different projects
        - same URL cannot be duplicated inside the same project
        """
        obj = URLRepository.find_by_project_and_url(
            session=session,
            project_id=project_id,
            url=url,
        )

        if obj is None:
            obj = URL(
                project_id=project_id,
                url=url,
                lastmod=lastmod,
                status=URLStatus.PENDING,
            )

            session.add(obj)

            if commit:
                session.commit()
                session.refresh(obj)

            return obj

        if lastmod is not None and obj.lastmod != lastmod:
            obj.lastmod = lastmod
            obj.status = URLStatus.PENDING
            obj.updated_at = datetime.now()

            if commit:
                session.commit()
                session.refresh(obj)

        return obj