import xml.etree.ElementTree as ET
from typing import List, Dict

from packages.core.logging import get_logger

logger = get_logger(__name__)

SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


class SitemapParser:

    def _safe_parse(self, xml: str):
        if not xml:
            logger.warning("empty_xml")
            return None

        try:
            # 🔥 encoding fix
            xml = xml.encode("utf-8", "ignore").decode("utf-8")
            return ET.fromstring(xml)

        except ET.ParseError as e:
            logger.warning(
                "xml_parse_failed",
                extra={"error": str(e)}
            )
            return None

    def parse(self, xml: str) -> List[Dict]:
        root = self._safe_parse(xml)
        if root is None:
            return []

        entries = []

        for url in root.findall(f".//{SITEMAP_NS}url"):
            loc = url.find(f"{SITEMAP_NS}loc")
            lastmod = url.find(f"{SITEMAP_NS}lastmod")

            if loc is None or not loc.text:
                continue

            entries.append({
                "url": loc.text.strip(),
                "lastmod": lastmod.text.strip() if lastmod is not None and lastmod.text else None
            })

        return entries

    def extract_links(self, xml: str) -> List[str]:
        root = self._safe_parse(xml)
        if root is None:
            return []

        links = []

        for loc in root.findall(f".//{SITEMAP_NS}loc"):
            if loc.text:
                links.append(loc.text.strip())

        return links