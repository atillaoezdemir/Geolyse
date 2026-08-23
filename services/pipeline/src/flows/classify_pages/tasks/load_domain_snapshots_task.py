from __future__ import annotations

from typing import cast
from urllib.parse import urlparse
from uuid import UUID

from prefect import get_run_logger, task

from flows.classify_pages.models.fetched_page import FetchedPage
from infra.db.session import get_session
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLContentSnapshotRepository import URLContentSnapshotRepository
from packages.core.db.repositories.URLRepository import URLRepository


@task(name="load-domain-snapshots")
def load_domain_snapshots_task(domain: str, limit: int) -> list[FetchedPage]:
    logger = get_run_logger()
    if limit <= 0:
        return []

    normalized_domain = _normalize_domain(domain)
    with get_session() as session:
        project = ProjectRepository.find_by_domain(session=session, domain=normalized_domain)
        if project is not None:
            urls = URLRepository.find_by_project(
                session=session,
                project_id=cast(UUID, project.id),
                limit=limit,
            )
        else:
            urls = [
                url_obj
                for url_obj in URLRepository.find_all(session=session)
                if _url_matches_domain(url_obj.url, normalized_domain)
            ][:limit]

        snapshots = URLContentSnapshotRepository.find_latest_by_url_ids(
            session=session,
            url_ids=[url_obj.id for url_obj in urls],
        )
        pages = [
            FetchedPage(
                url=url_obj.url,
                html=snapshot.raw_html,
                status_code=snapshot.status_code or 200,
            )
            for url_obj in urls
            if (snapshot := snapshots.get(url_obj.id)) is not None and snapshot.raw_html
        ]

    logger.info(
        "Loaded %d stored HTML snapshots for domain=%s", len(pages), normalized_domain
    )
    return pages


def _normalize_domain(domain_or_url: str) -> str:
    value = domain_or_url.strip()
    parsed = urlparse(value)
    if parsed.netloc:
        return parsed.netloc.lower()
    return value.removeprefix("https://").removeprefix("http://").strip("/").lower()


def _url_matches_domain(url: str, domain: str) -> bool:
    host = urlparse(url).netloc.lower()
    return host == domain or (not domain.startswith("www.") and host == f"www.{domain}")
