from typing import List, Dict, Any

from infra.db.session import get_session
from packages.core.db.repositories.URLRepository import URLRepository
from packages.core.logging import setup_logging
from packages.core.logging.enums import LogLevel
from services.pipeline.src.sitemap.service import SitemapService

setup_logging(LogLevel.INFO)


def fetch_and_insert_urls(url: str, limit: int = 20) -> None:
    """
    Fetch URLs from sitemap and insert them into the database.

    Args:
        url: The sitemap URL to fetch from
        limit: Maximum number of URLs to insert
    """
    service: SitemapService = SitemapService()
    entries: List[Dict[str, Any]] = service.fetch_all(url)

    print(f"Fetched {len(entries)} URLs")

    with get_session() as session:
        for e in entries[:limit]:
            URLRepository.upsert(session, e["url"], e.get("lastmod"))

    print(f"Inserted first {limit} URLs")


if __name__ == "__main__":
    fetch_and_insert_urls("https://www.uni-wuerzburg.de/sitemap.xml", limit=20)