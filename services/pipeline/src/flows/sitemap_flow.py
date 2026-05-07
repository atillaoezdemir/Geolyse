from prefect import flow

from infra.db.session import get_session
from packages.core.db.repositories.URLRepository import URLRepository
from services.pipeline.src.sitemap.service import SitemapService

from prefect import flow

from infra.db.session import get_session
from packages.core.db.repositories.URLRepository import URLRepository
from services.pipeline.src.sitemap.service import SitemapService


@flow
def sitemap_flow() -> None:
    print("FLOW STARTED")

    service = SitemapService()

    entries = service.fetch_all(
        "https://www.uni-wuerzburg.de/sitemap.xml"
    )

    print(f"FOUND {len(entries)} URLS")

    with get_session() as session:
        for e in entries:
            URLRepository.upsert(
                session,
                e["url"],
                e.get("lastmod")
            )

    print("FLOW FINISHED")


if __name__ == "__main__":
    sitemap_flow()