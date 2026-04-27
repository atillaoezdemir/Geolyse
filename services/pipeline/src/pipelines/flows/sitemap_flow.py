from prefect import flow
from pipelines.sitemap.service import SitemapService
from pipelines.db.repository import URLRepository

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@flow
def sitemap_flow():
    engine = create_engine("postgresql://user:pass@localhost:5433/app")
    Session = sessionmaker(bind=engine)
    db = Session()

    repo = URLRepository(db)
    service = SitemapService()

    entries = service.fetch_all("https://www.uni-wuerzburg.de/sitemap.xml")

    for e in entries:
        repo.upsert(e["url"], e["lastmod"])
