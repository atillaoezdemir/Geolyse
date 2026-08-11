from __future__ import annotations

from datetime import datetime, timezone
from typing import cast
from urllib.parse import urldefrag, urlparse, urlunparse
from uuid import UUID, uuid4

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.repositories.BaseRepository import BaseRepository


class URLRepository(BaseRepository[URL]):
    """
    URL-specific repository.

    URLs are scoped by project. One project represents one website.
    """

    @staticmethod
    def find_by_id(
        session: Session,
        entity_id: UUID,
    ) -> URL | None:
        stmt: Select[tuple[URL]] = select(URL).where(
            URL.id == entity_id,
        )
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
        stmt: Select[tuple[URL]] = select(URL).where(
            URL.project_id == project_id,
        )

        if limit is not None:
            stmt = stmt.limit(limit)

        return list(session.scalars(stmt).all())

    @staticmethod
    def find_by_project_and_url(
        session: Session,
        project_id: UUID,
        url: str,
    ) -> URL | None:
        session.flush()

        normalized_url = _normalize_url_for_storage(url)

        stmt: Select[tuple[URL]] = (
            select(URL)
            .where(URL.project_id == project_id)
            .where(URL.url == normalized_url)
            .limit(1)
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
    def find_pending_url_ids(
        session: Session,
        project_id: UUID,
        limit: int = 20,
    ) -> list[UUID]:
        pending_urls = URLRepository.find_pending_urls(
            session=session,
            project_id=project_id,
            limit=limit,
        )

        return [cast(UUID, url_obj.id) for url_obj in pending_urls]

    @staticmethod
    def find_by_status(
        session: Session,
        project_id: UUID,
        status: URLStatus,
        limit: int | None = None,
    ) -> list[URL]:
        stmt: Select[tuple[URL]] = (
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
    ) -> None:
        url_obj.status = URLStatus.PROCESSING
        url_obj.updated_at = _now()

    @staticmethod
    def mark_done(
        session: Session,
        url_obj: URL,
    ) -> None:
        now = _now()

        url_obj.status = URLStatus.DONE
        url_obj.last_crawled = now
        url_obj.updated_at = now
        url_obj.error = None

    @staticmethod
    def mark_failed(
        session: Session,
        url_obj: URL,
        error: str,
    ) -> None:
        url_obj.status = URLStatus.FAILED
        url_obj.error = error
        url_obj.retry_count = (url_obj.retry_count or 0) + 1
        url_obj.updated_at = _now()

    @staticmethod
    def store_page_extract(
        session: Session,
        url_obj: URL,
        h1: str | None,
        first_500_words: str,
    ) -> None:
        url_obj.h1 = h1.strip() if h1 else None

        cleaned_first_500_words = first_500_words.strip()
        url_obj.first_500_words = cleaned_first_500_words or None

        url_obj.updated_at = _now()

    @staticmethod
    def upsert(
        session: Session,
        project_id: UUID,
        url: str,
        lastmod: datetime | None = None,
        force_pending: bool = False,
    ) -> URL:
        """
        Insert or update a URL for a project.

        Uniqueness is project-scoped:
        - same URL can exist in different projects
        - same URL cannot be duplicated inside the same project
        """
        normalized_url = _normalize_url_for_storage(url)

        existing_url = URLRepository.find_by_project_and_url(
            session=session,
            project_id=project_id,
            url=normalized_url,
        )

        if existing_url is None:
            new_url = URL(
                id=uuid4(),
                project_id=project_id,
                url=normalized_url,
                lastmod=lastmod,
                status=URLStatus.PENDING,
            )

            session.add(new_url)
            session.flush()

            return new_url

        if force_pending:
            existing_url.status = URLStatus.PENDING
            existing_url.error = None
            existing_url.updated_at = _now()

        if lastmod is not None and existing_url.lastmod != lastmod:
            existing_url.lastmod = lastmod
            existing_url.status = URLStatus.PENDING
            existing_url.updated_at = _now()

        return existing_url


def _normalize_url_for_storage(url: str) -> str:
    stripped_url = url.strip()
    without_fragment, _ = urldefrag(stripped_url)

    parsed_url = urlparse(without_fragment)

    scheme = parsed_url.scheme or "https"
    netloc = parsed_url.netloc.lower()
    path = parsed_url.path or ""

    if not netloc:
        reparsed_url = urlparse(f"https://{without_fragment}")
        scheme = reparsed_url.scheme or "https"
        netloc = reparsed_url.netloc.lower()
        path = reparsed_url.path or ""

    if netloc == "thws.de":
        netloc = "www.thws.de"

    if scheme == "http" and netloc == "www.thws.de":
        scheme = "https"

    if path in {"", "/"}:
        path = ""
    else:
        path = path.rstrip("/")
        last_segment = path.rsplit("/", 1)[-1]

        if "." not in last_segment:
            path = f"{path}/"

    return urlunparse(
        (
            scheme,
            netloc,
            path,
            "",
            "",
            "",
        )
    )


def _now() -> datetime:
    return datetime.now(timezone.utc)
