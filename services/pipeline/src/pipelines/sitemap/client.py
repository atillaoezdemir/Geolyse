import time
import requests

from core.logging import get_logger

logger = get_logger(__name__)


class SitemapClient:

    def fetch(self, url: str, retries: int = 3, timeout: int = 10) -> str:
        for attempt in range(retries):
            try:
                logger.info(
                    "fetch_sitemap_start",
                    extra={"url": url, "attempt": attempt + 1}
                )

                response = requests.get(url, timeout=timeout)

                # ❗ status kontrol
                response.raise_for_status()

                # ❗ content-type kontrol (çok önemli)
                content_type = response.headers.get("Content-Type", "")
                if "xml" not in content_type:
                    logger.warning(
                        "invalid_content_type",
                        extra={"url": url, "content_type": content_type}
                    )
                    return ""

                logger.info(
                    "fetch_sitemap_success",
                    extra={"url": url, "status_code": response.status_code}
                )

                return response.text

            except requests.exceptions.Timeout:
                logger.warning(
                    "fetch_timeout",
                    extra={"url": url, "attempt": attempt + 1}
                )

            except requests.exceptions.RequestException as e:
                logger.error(
                    "fetch_failed",
                    extra={"url": url, "error": str(e), "attempt": attempt + 1}
                )

            # retry delay (basit backoff)
            time.sleep(1 + attempt)

        logger.error(
            "fetch_sitemap_give_up",
            extra={"url": url}
        )

        return ""