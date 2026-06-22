from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Iterable
from urllib.error import HTTPError, URLError
from urllib.parse import urldefrag, urljoin, urlparse
from urllib.request import Request, urlopen


@dataclass(frozen=True)
class DiscoveredPage:
    url: str
    lastmod: str | None = None
    h1: str | None = None
    first_500_words: str | None = None
    source: str = "internal_crawl"


class _HtmlPageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.text_parts: list[str] = []
        self.h1_parts: list[str] = []
        self._inside_h1 = False
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "noscript"}:
            self._skip_depth += 1
            return

        if tag == "h1":
            self._inside_h1 = True

        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript"} and self._skip_depth > 0:
            self._skip_depth -= 1

        if tag == "h1":
            self._inside_h1 = False

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return

        cleaned = " ".join(data.split())
        if not cleaned:
            return

        self.text_parts.append(cleaned)

        if self._inside_h1:
            self.h1_parts.append(cleaned)

    @property
    def text(self) -> str:
        return " ".join(self.text_parts)

    @property
    def h1(self) -> str | None:
        value = " ".join(self.h1_parts).strip()
        return value or None


class UrlDiscoveryService:
    def __init__(self, user_agent: str = "GeolyseBot/0.1") -> None:
        self.user_agent = user_agent

    def discover_without_sitemap(
        self,
        seed_url: str,
        max_urls: int = 200,
        timeout_seconds: int = 10,
    ) -> list[DiscoveredPage]:
        normalized_seed = self._normalize_seed_url(seed_url)
        allowed_netloc = urlparse(normalized_seed).netloc

        queue: list[str] = [normalized_seed]
        visited: set[str] = set()
        discovered: list[DiscoveredPage] = []

        while queue and len(discovered) < max_urls:
            current_url = queue.pop(0)

            if current_url in visited:
                continue

            visited.add(current_url)

            html = self._fetch_html(
                url=current_url,
                timeout_seconds=timeout_seconds,
            )

            if html is None:
                continue

            parser = _HtmlPageParser()
            parser.feed(html)

            discovered.append(
                DiscoveredPage(
                    url=current_url,
                    h1=parser.h1,
                    first_500_words=self._first_words(parser.text, limit=500),
                )
            )

            for link in self._internal_links(
                base_url=current_url,
                raw_links=parser.links,
                allowed_netloc=allowed_netloc,
            ):
                if link not in visited and link not in queue:
                    queue.append(link)

        return discovered

    def _fetch_html(self, url: str, timeout_seconds: int) -> str | None:
        request = Request(
            url,
            headers={"User-Agent": self.user_agent},
        )

        try:
            with urlopen(request, timeout=timeout_seconds) as response:
                content_type = response.headers.get("Content-Type", "")

                if "text/html" not in content_type:
                    return None

                charset = response.headers.get_content_charset() or "utf-8"
                body = response.read()

                return body.decode(charset, errors="replace")

        except (HTTPError, URLError, TimeoutError, OSError):
            return None

    def _internal_links(
        self,
        base_url: str,
        raw_links: Iterable[str],
        allowed_netloc: str,
    ) -> list[str]:
        result: list[str] = []

        for raw_link in raw_links:
            absolute_url = urljoin(base_url, raw_link)
            normalized_url = self._normalize_url(absolute_url)

            parsed = urlparse(normalized_url)

            if parsed.scheme not in {"http", "https"}:
                continue

            if parsed.netloc != allowed_netloc:
                continue

            result.append(normalized_url)

        return result

    def _normalize_seed_url(self, url: str) -> str:
        parsed = urlparse(url)

        if not parsed.scheme:
            url = f"https://{url}"

        return self._normalize_url(url)

    def _normalize_url(self, url: str) -> str:
        stripped_url = url.strip()
        without_fragment, _ = urldefrag(stripped_url)

        parsed_url = urlparse(without_fragment)

        if not parsed_url.scheme:
            parsed_url = parsed_url._replace(scheme="https")

        normalized_url = parsed_url._replace(
            fragment="",
            query="",
        ).geturl()

        return normalized_url
    def _first_words(self, text: str, limit: int) -> str:
        words = text.split()
        return " ".join(words[:limit])