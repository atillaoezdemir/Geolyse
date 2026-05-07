import time
from typing import List, Set

import requests
import xml.etree.ElementTree as ET


SITEMAP_NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"


def fetch_sitemap(url: str, retries: int = 3, timeout: int = 10) -> str:
    """
    Fetch sitemap XML with simple retry logic.
    """
    last_exc = None
    for attempt in range(retries):
        try:
            resp = requests.get(url, timeout=timeout)
            resp.raise_for_status()
            return resp.text
        except Exception as e:
            last_exc = e
            time.sleep(1 + attempt)

    raise RuntimeError(f"Failed to fetch sitemap after {retries} attempts: {url}") from last_exc


def parse_sitemap(xml_content: str) -> List[str]:
    """
    Extract all <loc> entries from sitemap XML.
    Works for both sitemap index and urlset.
    """
    root = ET.fromstring(xml_content)
    urls: List[str] = []

    for loc in root.findall(f".//{SITEMAP_NS}loc"):
        if loc.text:
            urls.append(loc.text.strip())

    return urls


def is_sitemap_url(url: str) -> bool:
    """
    Heuristic: determine if URL is another sitemap.
    """
    return "sitemap" in url and url.endswith(".xml") or "sitemap.xml" in url


def fetch_all_urls(sitemap_url: str, visited: Set[str] | None = None) -> List[str]:
    """
    Recursively fetch sitemap index -> sitemap -> page URLs.
    """
    if visited is None:
        visited = set()

    if sitemap_url in visited:
        return []

    visited.add(sitemap_url)

    print(f"[FETCH] {sitemap_url}")

    xml_content = fetch_sitemap(sitemap_url)
    urls = parse_sitemap(xml_content)

    all_urls: List[str] = []

    for url in urls:
        if is_sitemap_url(url):
            # recursive fetch
            all_urls.extend(fetch_all_urls(url, visited))
        else:
            all_urls.append(url)

    return all_urls


# ------------------------
# TESTS (simple)
# ------------------------

def _test_parse_basic():
    xml = """<?xml version="1.0" encoding="UTF-8"?>
    <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
      <url><loc>https://example.com/a</loc></url>
      <url><loc>https://example.com/b</loc></url>
    </urlset>
    """
    urls = parse_sitemap(xml)
    assert urls == ["https://example.com/a", "https://example.com/b"]


if __name__ == "__main__":
    sitemap_url = "https://www.uni-wuerzburg.de/sitemap.xml"

    all_urls = fetch_all_urls(sitemap_url)

    print(f"\nTotal URLs: {len(all_urls)}")
    print("Sample:", all_urls[:5])

    # run simple tests
    _test_parse_basic()

    print("\nAll tests passed.")