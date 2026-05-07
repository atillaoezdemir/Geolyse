import httpx

from packages.core.logging import get_logger

logger = get_logger(__name__)


class HTTPClient:

    async def fetch(self, url: str):
        async with httpx.AsyncClient(timeout=10) as client:
            logger.info("fetch_page", extra={"url": url})
            response = await client.get(url)
            response.raise_for_status()
            return response.text