from __future__ import annotations

import asyncio
import hashlib
from typing import Any, cast
from uuid import uuid4

from sqlalchemy import select

from crawler.http_client import FetchedPage
from crawler.worker import Worker
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot


def test_worker_persists_full_html_snapshot_and_versions_only_changed_content(db_session) -> None:
    project = Project(
        id=uuid4(),
        name="Snapshot test",
        domain="snapshot.example",
        base_url="https://snapshot.example",
        website_url="https://snapshot.example",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=[],
        data_sources=[],
    )
    url = URL(
        id=uuid4(),
        project_id=project.id,
        url="https://snapshot.example/page",
        status=URLStatus.PENDING,
    )
    db_session.add_all([project, url])

    first_html = _html_with_words(word_count=600)
    worker = Worker(db_session)
    cast(Any, worker.client).fetch = _fetcher(_fetched_page(url=url.url, html=first_html))

    assert asyncio.run(worker.process(url)) is True
    db_session.flush()

    snapshots = list(
        db_session.scalars(select(URLContentSnapshot).where(URLContentSnapshot.url_id == url.id))
    )
    assert len(snapshots) == 1
    first_snapshot = snapshots[0]
    assert first_snapshot.raw_html == first_html
    assert first_snapshot.h1 == "Full page heading"
    assert first_snapshot.title == "Full page title"
    assert len((first_snapshot.text_content or "").split()) > 500
    assert first_snapshot.source_hash == hashlib.sha256(first_html.encode()).hexdigest()
    assert first_snapshot.final_url == url.url
    assert first_snapshot.status_code == 200
    assert first_snapshot.content_type == "text/html; charset=utf-8"
    assert first_snapshot.content_length == len(first_html.encode())
    assert first_snapshot.etag == '"v1"'
    assert first_snapshot.last_modified == "Wed, 22 Aug 2026 10:00:00 GMT"
    assert first_snapshot.is_complete is True
    assert first_snapshot.fetched_at is not None
    assert url.status == URLStatus.DONE

    assert asyncio.run(worker.process(url)) is True
    db_session.flush()
    assert len(
        list(
            db_session.scalars(
                select(URLContentSnapshot).where(URLContentSnapshot.url_id == url.id)
            )
        )
    ) == 1

    changed_html = _html_with_words(word_count=601)
    cast(Any, worker.client).fetch = _fetcher(
        _fetched_page(url=url.url, html=changed_html, etag='"v2"')
    )
    assert asyncio.run(worker.process(url)) is True
    db_session.flush()

    snapshots = list(
        db_session.scalars(
            select(URLContentSnapshot)
            .where(URLContentSnapshot.url_id == url.id)
            .order_by(URLContentSnapshot.created_at)
        )
    )
    assert len(snapshots) == 2
    assert snapshots[-1].source_hash == hashlib.sha256(changed_html.encode()).hexdigest()
    assert len((snapshots[-1].text_content or "").split()) > 500


def _fetcher(page: FetchedPage):
    async def fetch(_: str) -> FetchedPage:
        return page

    return fetch


def _fetched_page(url: str, html: str, etag: str = '"v1"') -> FetchedPage:
    raw_html = html.encode()
    return FetchedPage(
        original_url=url,
        final_url=url,
        status_code=200,
        content=html,
        raw_content=raw_html,
        content_type="text/html; charset=utf-8",
        etag=etag,
        last_modified="Wed, 22 Aug 2026 10:00:00 GMT",
    )


def _html_with_words(word_count: int) -> str:
    words = " ".join(f"content-{index}" for index in range(word_count))
    return (
        "<html><head><title>Full page title</title></head><body>"
        "<main><h1>Full page heading</h1>"
        f"<p>{words}</p></main></body></html>"
    )
