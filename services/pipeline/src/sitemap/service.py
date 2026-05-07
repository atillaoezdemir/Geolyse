from services.pipeline.src.sitemap.client import SitemapClient
from services.pipeline.src.sitemap.parser import SitemapParser


class SitemapService:

    def __init__(self):
        self.client = SitemapClient()
        self.parser = SitemapParser()

    def fetch_all(self, url: str, visited=None):
        if visited is None:
            visited = set()

        if url in visited:
            return []

        visited.add(url)

        xml = self.client.fetch(url)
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
                    results.extend(self.fetch_all(link, visited))

            return results

        elif root.tag.endswith("urlset"):
            # FINAL DATA
            return self.parser.parse(xml)

        return []