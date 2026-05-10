from prefect import flow

from infra.db.session import get_session
from packages.core.db.repositories.URLRepository import URLRepository
from flows.sitemap.service import SitemapService


@flow(name="sitemap-flow")
def sitemap_flow(sitemap_url: str) -> None:
    service = SitemapService()
    entries = service.fetch_all(sitemap_url)

    with get_session() as session:
        for entry in entries:
            URLRepository.upsert(
                session,
                entry["url"],
                entry.get("lastmod"),
            )