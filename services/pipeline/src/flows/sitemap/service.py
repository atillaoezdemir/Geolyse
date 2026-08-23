from collections.abc import Callable

from flows.sitemap.client import SitemapClient
from flows.sitemap.parser import SitemapParser


class SitemapService:
    def __init__(self, timeout_seconds: int = 10, retry_count: int = 2):
        self.client = SitemapClient()
        self.parser = SitemapParser()
        self.timeout_seconds = timeout_seconds
        self.retry_count = retry_count

    def fetch_all(
        self,
        url: str,
        visited: set[str] | None = None,
        is_url_allowed: Callable[[str], bool] | None = None,
    ) -> list[dict[str, str | None]]:
        if visited is None:
            visited = set()

        if url in visited or (is_url_allowed is not None and not is_url_allowed(url)):
            return []

        visited.add(url)

        xml = self.client.fetch(
            url,
            retries=self.retry_count,
            timeout=self.timeout_seconds,
        )
        if not xml:
            return []

        root = self.parser._safe_parse(xml)
        if root is None:
            return []

        if root.tag.endswith("sitemapindex"):
            links = self.parser.extract_links(xml)

            results = []
            for link in links:
                if "sitemap" in link:
                    results.extend(self.fetch_all(link, visited, is_url_allowed))

            return results

        elif root.tag.endswith("urlset"):
            # FINAL DATA
            return self.parser.parse(xml)

        return []
