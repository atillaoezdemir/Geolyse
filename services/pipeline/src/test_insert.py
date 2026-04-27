from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from pipelines.sitemap.service import SitemapService
from pipelines.db.repository import URLRepository
from core.logging import setup_logging
from core.logging.enums import LogLevel

setup_logging(LogLevel.INFO)
engine = create_engine("postgresql://user:pass@localhost:5433/app")
Session = sessionmaker(bind=engine)
db = Session()

repo = URLRepository(db)
service = SitemapService()

entries = service.fetch_all("https://www.uni-wuerzburg.de/sitemap.xml")

print(f"Fetched {len(entries)} URLs")

for e in entries[:20]:
    repo.upsert(e["url"], e["lastmod"])

print("Inserted first 20 URLs")