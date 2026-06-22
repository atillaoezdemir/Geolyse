from __future__ import annotations

from datetime import datetime
from typing import Any
from uuid import UUID

from prefect import flow, get_run_logger

from flows.sitemap.service import SitemapService
from flows.sitemap.url_discovery_service import UrlDiscoveryService
from flows.thws_project import (
    THWS_SEED_URL,
    THWS_SITEMAP_URL,
    get_or_create_thws_project_id,
)
from infra.db.session import get_session
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLRepository import URLRepository


DEFAULT_MAX_DISCOVERED_URLS = 200


@flow(name="sitemap-flow")
def sitemap_flow(
    project_id: UUID | None = None,
    sitemap_url: str | None = THWS_SITEMAP_URL,
    seed_url: str = THWS_SEED_URL,
    max_discovered_urls: int = DEFAULT_MAX_DISCOVERED_URLS,
) -> None:
    logger = get_run_logger()

    resolved_project_id = project_id or get_or_create_thws_project_id()

    logger.info("Starting URL discovery for project_id=%s", resolved_project_id)

    with get_session() as session:
        project = ProjectRepository.find_by_id(
            session=session,
            entity_id=resolved_project_id,
        )

        if project is None:
            raise ValueError(f"Project not found: {resolved_project_id}")

        sitemap_entries = _fetch_sitemap_entries(
            sitemap_url=sitemap_url,
        )

        if sitemap_entries:
            logger.info("Fetched %d URLs from sitemap", len(sitemap_entries))

            for entry in sitemap_entries:
                URLRepository.upsert(
                    session=session,
                    project_id=resolved_project_id,
                    url=str(entry["url"]),
                    lastmod=_parse_lastmod(entry.get("lastmod")),
                )

            logger.info("Upserted %d sitemap URLs", len(sitemap_entries))
            return

        logger.info(
            "No sitemap configured/found. Falling back to internal link discovery.",
        )

        discovery_service = UrlDiscoveryService()
        discovered_pages = discovery_service.discover_without_sitemap(
            seed_url=seed_url,
            max_urls=max_discovered_urls,
        )

        logger.info("Discovered %d URLs without sitemap", len(discovered_pages))

        for page in discovered_pages[:20]:
            logger.info("Discovered URL: %s", page.url)

        for page in discovered_pages:
            URLRepository.upsert(
                session=session,
                project_id=resolved_project_id,
                url=page.url,
                lastmod=_parse_lastmod(page.lastmod),
            )

        logger.info("Upserted %d discovered URLs", len(discovered_pages))


def _fetch_sitemap_entries(
    sitemap_url: str | None,
) -> list[dict[str, Any]]:
    if sitemap_url is None or not sitemap_url.strip():
        return []

    sitemap_service = SitemapService()

    try:
        return sitemap_service.fetch_all(sitemap_url)
    except Exception:
        return []


def _parse_lastmod(value: Any) -> datetime | None:
    if value is None:
        return None

    if isinstance(value, datetime):
        return value

    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None

    return None


if __name__ == "__main__":
    sitemap_flow()
