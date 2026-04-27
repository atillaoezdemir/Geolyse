from pipelines.crawler.http_client import HTTPClient
from core.logging import get_logger
logger = get_logger(__name__)


class Worker:

    def __init__(self, repo):
        self.repo = repo
        self.client = HTTPClient()

    async def process(self, obj):
        try:
            self.repo.mark_processing(obj)

            content = await self.client.fetch(obj.url)

            # TODO: parse/store content

            self.repo.mark_done(obj)

        except Exception as e:
            logger.error("fetch_failed", extra={"url": obj.url, "error": str(e)})
            self.repo.mark_failed(obj, str(e))