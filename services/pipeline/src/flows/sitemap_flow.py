from prefect import flow

from infra.db.session import get_session
from packages.core.db.repositories.URLRepository import URLRepository
from services.pipeline.src.sitemap.service import SitemapService


@flow
def sitemap_flow() -> None:
    service: SitemapService = SitemapService()
    entries = service.fetch_all("https://www.uni-wuerzburg.de/sitemap.xml")

    with get_session() as session:
        for e in entries:
            URLRepository.upsert(session, e["url"], e.get("lastmod"))
