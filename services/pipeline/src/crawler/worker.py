from packages.core.db.repositories.URLRepository import URLRepository
from packages.core.logging import get_logger
from services.pipeline.src.crawler.http_client import HTTPClient

logger = get_logger(__name__)


class Worker:

    def __init__(self, db):
        self.db = db
        self.client = HTTPClient()

    async def process(self, obj):
        try:
            URLRepository.mark_processing(self.db, obj)

            await self.client.fetch(obj.url)  # noqa: F841

            # TODO: parse/store content

            URLRepository.mark_done(self.db, obj)

        except Exception as e:
            logger.error("fetch_failed", extra={"url": obj.url, "error": str(e)})
            URLRepository.mark_failed(self.db, obj, str(e))