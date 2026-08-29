from __future__ import annotations

import socket
from dataclasses import dataclass, field
from heapq import heappop, heappush
from html.parser import HTMLParser
from typing import Iterable
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
from urllib.robotparser import RobotFileParser

from packages.core.crawl_config import ProjectCrawlConfig
from packages.core.crawl_priority import (
    CrawlPriority,
    calculate_url_priority,
    normalize_url_for_crawl,
)
from packages.core.logging import get_logger


DEFAULT_HTML_GET_TIMEOUT_SECONDS = 10
DEFAULT_PDF_HEAD_TIMEOUT_SECONDS = 5
SUPPORTED_HEAD_STATUS_CODES = range(200, 400)

logger = get_logger(__name__)


@dataclass(frozen=True)
class DiscoveredPdfLink:
    source_page_url: str
    pdf_url: str
    anchor_text: str | None = None
    source_priority: int = int(CrawlPriority.FALLBACK)
    source_priority_reason: str = "fallback"
    discovery_depth: int = 0


@dataclass(frozen=True)
class DiscoveredPage:
    url: str
    lastmod: str | None = None
    h1: str | None = None
    first_500_words: str | None = None
    pdf_links: tuple[DiscoveredPdfLink, ...] = ()
    links_found_count: int = 0
    internal_links_queued_count: int = 0
    source: str = "internal_crawl"
    discovery_depth: int = 0
    crawl_priority: int = int(CrawlPriority.FALLBACK)
    crawl_priority_reason: str = "fallback"


@dataclass(frozen=True)
class _AnchorLink:
    href: str
    text: str | None


@dataclass(order=True, frozen=True)
class _QueuedUrl:
    priority: int
    discovery_depth: int
    discovery_order: int
    url: str = field(compare=False)
    priority_reason: str = field(compare=False)


class _HtmlPageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.anchor_links: list[_AnchorLink] = []
        self.text_parts: list[str] = []
        self.h1_parts: list[str] = []
        self._inside_h1 = False
        self._skip_depth = 0
        self._active_anchor_href: str | None = None
        self._active_anchor_text_parts: list[str] = []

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
                self._active_anchor_href = href
                self._active_anchor_text_parts = []

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "noscript"} and self._skip_depth > 0:
            self._skip_depth -= 1

        if tag == "h1":
            self._inside_h1 = False

        if tag == "a" and self._active_anchor_href is not None:
            anchor_text = " ".join(self._active_anchor_text_parts).strip() or None
            self.anchor_links.append(
                _AnchorLink(
                    href=self._active_anchor_href,
                    text=anchor_text,
                )
            )
            self._active_anchor_href = None
            self._active_anchor_text_parts = []

    def handle_data(self, data: str) -> None:
        if self._skip_depth > 0:
            return

        cleaned = " ".join(data.split())

        if not cleaned:
            return

        self.text_parts.append(cleaned)

        if self._inside_h1:
            self.h1_parts.append(cleaned)

        if self._active_anchor_href is not None:
            self._active_anchor_text_parts.append(cleaned)

    @property
    def text(self) -> str:
        return " ".join(self.text_parts)

    @property
    def h1(self) -> str | None:
        value = " ".join(self.h1_parts).strip()
        return value or None


class UrlDiscoveryService:
    def __init__(
        self,
        user_agent: str = "GeolyseBot/0.1",
        scope_config: ProjectCrawlConfig | None = None,
    ) -> None:
        self.user_agent = user_agent
        self.scope_config = scope_config
        self._robots_by_origin: dict[str, RobotFileParser | None] = {}

    def discover_without_sitemap(
        self,
        seed_url: str,
        max_urls: int = 200,
        max_depth: int | None = None,
        timeout_seconds: int = DEFAULT_HTML_GET_TIMEOUT_SECONDS,
        pdf_head_timeout_seconds: int = DEFAULT_PDF_HEAD_TIMEOUT_SECONDS,
        retry_count: int | None = None,
        respect_robots_txt: bool | None = None,
        max_pdfs: int | None = None,
        max_pdfs_per_page: int | None = None,
        discover_pdf_links: bool = True,
        project_id: str | None = None,
    ) -> list[DiscoveredPage]:
        normalized_seed = self._normalize_seed_url(seed_url)
        scope_config = self._resolve_scope_config(normalized_seed)
        resolved_max_depth = scope_config.max_depth if max_depth is None else max_depth
        resolved_retry_count = scope_config.retry_count if retry_count is None else retry_count
        resolved_respect_robots = (
            scope_config.respect_robots_txt
            if respect_robots_txt is None
            else respect_robots_txt
        )
        resolved_pdf_limit = (
            scope_config.max_pdfs_per_page
            if max_pdfs_per_page is None
            else max_pdfs_per_page
        )
        resolved_max_pdfs = scope_config.max_pdfs if max_pdfs is None else max_pdfs

        seed_priority = calculate_url_priority(normalized_seed, config=scope_config)
        if not seed_priority.is_allowed:
            raise ValueError(f"Seed URL is outside project crawl scope: {seed_priority.reason}")
        queue: list[_QueuedUrl] = [
            _QueuedUrl(
                priority=int(seed_priority.priority),
                discovery_depth=0,
                discovery_order=0,
                url=normalized_seed,
                priority_reason=seed_priority.reason,
            )
        ]
        queued_urls: set[str] = {normalized_seed}
        visited: set[str] = set()
        checked_pdf_urls: set[str] = set()
        checked_pdf_url_results: dict[str, bool] = {}
        discovered_pdf_urls: set[str] = set()
        discovered: list[DiscoveredPage] = []
        discovery_order = 1

        while queue and len(discovered) < max_urls:
            queued_url = heappop(queue)
            queued_urls.discard(queued_url.url)
            current_url = queued_url.url

            if current_url in visited:
                logger.info(
                    "internal_discovery_page_already_visited",
                    extra={"project_id": project_id, "url": current_url, "page_url": current_url},
                )
                continue

            visited.add(current_url)
            if resolved_respect_robots and not self._can_fetch_by_robots(
                current_url,
                timeout_seconds=timeout_seconds,
                retry_count=resolved_retry_count,
            ):
                logger.info(
                    "url_rejected_by_scope",
                    extra={"project_id": project_id, "url": current_url, "reason": "robots_denied"},
                )
                continue
            logger.info(
                "internal_discovery_fetch_html_started",
                extra={
                    "url": current_url,
                    "page_url": current_url,
                    "project_id": project_id,
                    "timeout_seconds": timeout_seconds,
                    "discovered_count": len(discovered),
                    "max_urls": max_urls,
                },
            )

            html = self._fetch_html(
                url=current_url,
                timeout_seconds=timeout_seconds,
                retry_count=resolved_retry_count,
            )

            if html is None:
                logger.info(
                    "internal_discovery_fetch_html_failed",
                    extra={"project_id": project_id, "url": current_url, "page_url": current_url},
                )
                continue

            parser = _HtmlPageParser()
            parser.feed(html)
            logger.info(
                "internal_discovery_fetch_html_completed",
                extra={
                    "url": current_url,
                    "page_url": current_url,
                    "project_id": project_id,
                    "link_count": len(parser.links),
                    "anchor_count": len(parser.anchor_links),
                },
            )

            pdf_links: list[DiscoveredPdfLink] = []
            if discover_pdf_links:
                remaining_pdf_slots = max(resolved_max_pdfs - len(discovered_pdf_urls), 0)
                page_pdf_limit = min(resolved_pdf_limit, remaining_pdf_slots)
                if page_pdf_limit > 0:
                    pdf_links = self._pdf_links(
                        source_page_url=current_url,
                        anchors=parser.anchor_links,
                        timeout_seconds=pdf_head_timeout_seconds,
                        checked_pdf_urls=checked_pdf_urls,
                        checked_pdf_url_results=checked_pdf_url_results,
                        source_priority=queued_url.priority,
                        source_priority_reason=queued_url.priority_reason,
                        discovery_depth=queued_url.discovery_depth,
                        max_links=page_pdf_limit,
                    )
                discovered_pdf_urls.update(link.pdf_url for link in pdf_links)

            queued_internal_links = 0

            for link in self._internal_links(
                base_url=current_url,
                raw_links=parser.links,
            ):
                if link not in visited and link not in queued_urls:
                    next_depth = queued_url.discovery_depth + 1
                    if next_depth > resolved_max_depth:
                        logger.debug(
                            "url_rejected_by_scope",
                            extra={"url": link, "reason": "max_depth_reached", "depth": next_depth},
                        )
                        continue
                    if len(discovered) + 1 + len(queue) >= max_urls:
                        logger.info(
                            "internal_discovery_max_urls_reached",
                            extra={
                                "max_urls": max_urls,
                                "project_id": project_id,
                                "discovered_count": len(discovered),
                                "queue_size": len(queue),
                            },
                        )
                        break
                    link_priority = calculate_url_priority(
                        link,
                        config=scope_config,
                        discovery_depth=next_depth,
                    )
                    if not link_priority.is_allowed:
                        logger.debug(
                            "url_rejected_by_scope",
                            extra={"url": link, "reason": link_priority.reason},
                        )
                        continue
                    heappush(
                        queue,
                        _QueuedUrl(
                            priority=int(link_priority.priority),
                            discovery_depth=next_depth,
                            discovery_order=discovery_order,
                            url=link,
                            priority_reason=link_priority.reason,
                        ),
                    )
                    discovery_order += 1
                    queued_urls.add(link)
                    queued_internal_links += 1
                    logger.debug(
                        "url_prioritized",
                        extra={
                            "url": link,
                            "priority": int(link_priority.priority),
                            "priority_reason": link_priority.reason,
                            "discovery_depth": next_depth,
                            "source_url": current_url,
                        },
                    )

            first_500_words = self._first_words(parser.text, limit=500)
            discovered.append(
                DiscoveredPage(
                    url=current_url,
                    h1=parser.h1,
                    first_500_words=first_500_words,
                    pdf_links=tuple(pdf_links),
                    links_found_count=len(parser.links),
                    internal_links_queued_count=queued_internal_links,
                    discovery_depth=queued_url.discovery_depth,
                    crawl_priority=queued_url.priority,
                    crawl_priority_reason=queued_url.priority_reason,
                )
            )

            logger.info(
                "html_page_processed",
                extra={
                    "url": current_url,
                    "page_url": current_url,
                    "project_id": project_id,
                    "status_code": None,
                    "h1": parser.h1,
                    "first_500_words_length": len(first_500_words),
                    "links_found_count": len(parser.links),
                    "queued_internal_links": queued_internal_links,
                    "internal_links_queued_count": queued_internal_links,
                    "pdf_links_found_count": len(pdf_links),
                    "pdf_links_discovered": len(pdf_links),
                    "pdf_links_discovered_count": len(pdf_links),
                    "queue_size": len(queue),
                    "discovered_count": len(discovered),
                    "visited_count": len(visited),
                    "visited_url_count": len(visited),
                    "max_discovered_urls": max_urls,
                    "crawl_priority": queued_url.priority,
                    "crawl_priority_reason": queued_url.priority_reason,
                    "discovery_depth": queued_url.discovery_depth,
                },
            )

            if len(discovered) >= max_urls:
                logger.info(
                    "internal_discovery_max_urls_reached",
                    extra={
                        "max_urls": max_urls,
                        "max_discovered_urls": max_urls,
                        "project_id": project_id,
                        "discovered_count": len(discovered),
                        "queue_size": len(queue),
                    },
                )

        return discovered

    def _fetch_html(self, url: str, timeout_seconds: int, retry_count: int = 0) -> str | None:
        request = Request(
            url,
            headers={"User-Agent": self.user_agent},
        )

        for attempt in range(retry_count + 1):
            try:
                with urlopen(request, timeout=timeout_seconds) as response:
                    response_url = response.geturl()
                    final_url = response_url if isinstance(response_url, str) else url
                    final_scope = calculate_url_priority(final_url, config=self.scope_config)
                    if not final_scope.is_allowed:
                        logger.warning(
                            "url_rejected_by_scope",
                            extra={
                                "url": url,
                                "final_url": final_url,
                                "reason": "redirect_outside_scope",
                            },
                        )
                        return None
                    content_type = response.headers.get("Content-Type", "")
                    if "text/html" not in content_type:
                        logger.info(
                            "internal_discovery_fetch_html_unsupported_content_type",
                            extra={"url": url, "content_type": content_type},
                        )
                        return None
                    charset = response.headers.get_content_charset() or "utf-8"
                    return response.read().decode(charset, errors="replace")
            except (TimeoutError, socket.timeout) as exc:
                logger.warning(
                    "internal_discovery_fetch_html_timeout",
                    extra={
                        "url": url,
                        "timeout_seconds": timeout_seconds,
                        "attempt": attempt + 1,
                        "error": str(exc),
                    },
                )
            except (HTTPError, URLError, OSError) as exc:
                logger.warning(
                    "internal_discovery_fetch_html_failed",
                    extra={"url": url, "attempt": attempt + 1, "error": str(exc)},
                )
        return None

    def discover_pdf_links_from_html(
        self,
        source_page_url: str,
        html: str,
        allowed_netloc: str | None = None,
        timeout_seconds: int = DEFAULT_PDF_HEAD_TIMEOUT_SECONDS,
        check_content_type: bool = True,
        checked_pdf_urls: set[str] | None = None,
        checked_pdf_url_results: dict[str, bool] | None = None,
        max_links: int | None = None,
    ) -> list[DiscoveredPdfLink]:
        normalized_source_page_url = self._normalize_seed_url(source_page_url)
        self._resolve_scope_config(normalized_source_page_url, allowed_netloc=allowed_netloc)

        parser = _HtmlPageParser()
        parser.feed(html)

        return self._pdf_links(
            source_page_url=normalized_source_page_url,
            anchors=parser.anchor_links,
            timeout_seconds=timeout_seconds,
            check_content_type=check_content_type,
            checked_pdf_urls=checked_pdf_urls,
            checked_pdf_url_results=checked_pdf_url_results,
            max_links=max_links,
        )

    def discover_pdf_links_for_pages(
        self,
        page_urls: Iterable[str],
        allowed_netloc: str | None = None,
        timeout_seconds: int = DEFAULT_HTML_GET_TIMEOUT_SECONDS,
        pdf_head_timeout_seconds: int = DEFAULT_PDF_HEAD_TIMEOUT_SECONDS,
        project_id: str | None = None,
        retry_count: int | None = None,
        respect_robots_txt: bool | None = None,
        max_pdfs_per_page: int | None = None,
        max_pdfs: int | None = None,
    ) -> dict[str, list[DiscoveredPdfLink]]:
        pdf_links_by_page_url: dict[str, list[DiscoveredPdfLink]] = {}
        checked_pdf_urls: set[str] = set()
        checked_pdf_url_results: dict[str, bool] = {}
        discovered_pdf_urls: set[str] = set()

        for page_url in page_urls:
            normalized_page_url = self._normalize_seed_url(page_url)
            scope_config = self._resolve_scope_config(
                normalized_page_url, allowed_netloc=allowed_netloc
            )
            resolved_max_pdfs = scope_config.max_pdfs if max_pdfs is None else max_pdfs
            if len(discovered_pdf_urls) >= resolved_max_pdfs:
                break
            resolved_retry_count = scope_config.retry_count if retry_count is None else retry_count
            resolved_respect_robots = (
                scope_config.respect_robots_txt
                if respect_robots_txt is None
                else respect_robots_txt
            )
            if resolved_respect_robots and not self._can_fetch_by_robots(
                normalized_page_url,
                timeout_seconds=timeout_seconds,
                retry_count=resolved_retry_count,
            ):
                logger.info(
                    "url_rejected_by_scope",
                    extra={"project_id": project_id, "url": normalized_page_url, "reason": "robots_denied"},
                )
                continue
            page_priority = calculate_url_priority(
                normalized_page_url,
                config=scope_config,
            )
            if not page_priority.is_allowed:
                continue
            logger.info(
                "internal_discovery_fetch_html_started",
                extra={
                    "url": normalized_page_url,
                    "page_url": normalized_page_url,
                    "project_id": project_id,
                    "timeout_seconds": timeout_seconds,
                },
            )
            html = self._fetch_html(
                url=normalized_page_url,
                timeout_seconds=timeout_seconds,
                retry_count=resolved_retry_count,
            )

            if html is None:
                logger.info(
                    "internal_discovery_fetch_html_failed",
                    extra={
                        "project_id": project_id,
                        "url": normalized_page_url,
                        "page_url": normalized_page_url,
                    },
                )
                continue

            parser = _HtmlPageParser()
            parser.feed(html)
            per_page_limit = (
                scope_config.max_pdfs_per_page
                if max_pdfs_per_page is None
                else max_pdfs_per_page
            )
            pdf_links = self._pdf_links(
                source_page_url=normalized_page_url,
                anchors=parser.anchor_links,
                timeout_seconds=pdf_head_timeout_seconds,
                checked_pdf_urls=checked_pdf_urls,
                checked_pdf_url_results=checked_pdf_url_results,
                source_priority=int(page_priority.priority),
                source_priority_reason=page_priority.reason,
                max_links=min(per_page_limit, resolved_max_pdfs - len(discovered_pdf_urls)),
            )
            discovered_pdf_urls.update(link.pdf_url for link in pdf_links)
            first_500_words = self._first_words(parser.text, limit=500)
            pdf_links_by_page_url[normalized_page_url] = pdf_links

            logger.info(
                "html_page_processed",
                extra={
                    "url": normalized_page_url,
                    "page_url": normalized_page_url,
                    "project_id": project_id,
                    "status_code": None,
                    "h1": parser.h1,
                    "first_500_words_length": len(first_500_words),
                    "links_found_count": len(parser.links),
                    "internal_links_queued_count": 0,
                    "pdf_links_found_count": len(pdf_links),
                    "max_discovered_urls": None,
                    "crawl_priority": int(page_priority.priority),
                    "crawl_priority_reason": page_priority.reason,
                },
            )

        return pdf_links_by_page_url

    def _internal_links(
        self,
        base_url: str,
        raw_links: Iterable[str],
    ) -> list[str]:
        result: list[str] = []

        for raw_link in raw_links:
            if self._should_skip_raw_href(raw_link):
                continue

            absolute_url = urljoin(base_url, raw_link)
            normalized_url = self._normalize_url(absolute_url)

            if normalized_url is None:
                continue

            parsed = urlparse(normalized_url)

            if parsed.scheme not in {"http", "https"}:
                continue

            scope_result = calculate_url_priority(normalized_url, config=self.scope_config)
            if not scope_result.is_allowed:
                continue

            result.append(normalized_url)

        return result

    def _normalize_seed_url(self, url: str) -> str:
        parsed = urlparse(url)

        if not parsed.scheme:
            url = f"https://{url}"

        normalized_url = self._normalize_url(url)

        if normalized_url is None:
            raise ValueError(f"Unable to normalize seed URL: {url}")

        return normalized_url

    def _normalize_url(self, url: str) -> str | None:
        return normalize_url_for_crawl(url, preserve_query=False)

    def _pdf_links(
        self,
        source_page_url: str,
        anchors: Iterable[_AnchorLink],
        timeout_seconds: int,
        check_content_type: bool = True,
        checked_pdf_urls: set[str] | None = None,
        checked_pdf_url_results: dict[str, bool] | None = None,
        source_priority: int | None = None,
        source_priority_reason: str | None = None,
        discovery_depth: int = 0,
        max_links: int | None = None,
    ) -> list[DiscoveredPdfLink]:
        pdf_links: list[DiscoveredPdfLink] = []
        seen_pdf_urls: set[str] = set()
        resolved_checked_pdf_urls = checked_pdf_urls if checked_pdf_urls is not None else set()
        resolved_checked_pdf_url_results = (
            checked_pdf_url_results if checked_pdf_url_results is not None else {}
        )
        resolved_source_priority = source_priority
        resolved_source_priority_reason = source_priority_reason

        if resolved_source_priority is None or resolved_source_priority_reason is None:
            priority_result = calculate_url_priority(source_page_url, config=self.scope_config)
            resolved_source_priority = int(priority_result.priority)
            resolved_source_priority_reason = priority_result.reason

        for anchor in anchors:
            if self._should_skip_raw_href(anchor.href):
                continue

            pdf_url = self._normalize_pdf_url(
                base_url=source_page_url,
                href=anchor.href,
            )

            if pdf_url is None:
                continue

            parsed_pdf_url = urlparse(pdf_url)

            if parsed_pdf_url.scheme not in {"http", "https"}:
                continue

            scope_result = calculate_url_priority(pdf_url, config=self.scope_config)
            if not scope_result.is_allowed:
                continue
            if self.scope_config and self.scope_config.respect_robots_txt and not self._can_fetch_by_robots(
                pdf_url,
                timeout_seconds=timeout_seconds,
                retry_count=self.scope_config.retry_count,
            ):
                continue

            is_pdf = self._is_pdf_url(pdf_url)

            if (
                not is_pdf
                and check_content_type
                and self._should_check_pdf_content_type(
                    pdf_url=pdf_url,
                    anchor_text=anchor.text,
                )
            ):
                if pdf_url in resolved_checked_pdf_url_results:
                    is_pdf = resolved_checked_pdf_url_results[pdf_url]
                    logger.debug(
                        "pdf_head_check_skipped_already_checked",
                        extra={"pdf_url": pdf_url, "is_pdf": is_pdf},
                    )
                else:
                    resolved_checked_pdf_urls.add(pdf_url)
                    try:
                        is_pdf = self._is_pdf_content_type(
                            url=pdf_url,
                            timeout_seconds=timeout_seconds,
                            retry_count=self.scope_config.retry_count if self.scope_config else 0,
                        )
                    except Exception as exc:
                        logger.debug(
                            "pdf_head_check_failed",
                            extra={"url": pdf_url, "error": str(exc)},
                        )
                        is_pdf = False
                    resolved_checked_pdf_url_results[pdf_url] = is_pdf

            if not is_pdf:
                continue

            if pdf_url in seen_pdf_urls:
                continue

            resolved_checked_pdf_urls.add(pdf_url)
            seen_pdf_urls.add(pdf_url)
            pdf_links.append(
                DiscoveredPdfLink(
                    source_page_url=source_page_url,
                    pdf_url=pdf_url,
                    anchor_text=anchor.text,
                    source_priority=resolved_source_priority,
                    source_priority_reason=resolved_source_priority_reason,
                    discovery_depth=discovery_depth,
                )
            )
            logger.debug(
                "pdf_prioritized",
                extra={
                    "pdf_url": pdf_url,
                    "source_url": source_page_url,
                    "priority": resolved_source_priority,
                    "priority_reason": f"inherited_from_{resolved_source_priority_reason}",
                    "discovery_depth": discovery_depth,
                },
            )
            if max_links is not None and len(pdf_links) >= max_links:
                break

        return pdf_links

    def _normalize_pdf_url(
        self,
        base_url: str,
        href: str,
    ) -> str | None:
        return normalize_url_for_crawl(
            href,
            base_url=base_url,
            preserve_query=True,
        )

    def _is_pdf_url(
        self,
        url: str,
    ) -> bool:
        lower_url = url.lower()
        parsed_url = urlparse(lower_url)

        return parsed_url.path.endswith(".pdf") or ".pdf?" in lower_url

    def _is_pdf_content_type(
        self,
        url: str,
        timeout_seconds: int,
        retry_count: int = 0,
    ) -> bool:
        logger.debug(
            "pdf_head_check_started",
            extra={"url": url, "timeout_seconds": timeout_seconds},
        )
        request = Request(
            url,
            headers={"User-Agent": self.user_agent},
            method="HEAD",
        )

        for attempt in range(retry_count + 1):
            try:
                with urlopen(request, timeout=timeout_seconds) as response:
                    response_url = response.geturl()
                    final_url = response_url if isinstance(response_url, str) else url
                    final_scope = calculate_url_priority(final_url, config=self.scope_config)
                    if not final_scope.is_allowed:
                        logger.debug(
                            "pdf_head_check_failed",
                            extra={"url": url, "reason": "redirect_outside_scope"},
                        )
                        return False
                    if response.status not in SUPPORTED_HEAD_STATUS_CODES:
                        logger.debug(
                            "pdf_head_check_unsupported_status",
                            extra={"url": url, "status_code": response.status},
                        )
                        return False
                    content_type = response.headers.get("Content-Type", "")
                    return "application/pdf" in content_type.lower()
            except (TimeoutError, socket.timeout) as exc:
                logger.debug(
                    "pdf_head_check_timeout",
                    extra={
                        "url": url,
                        "timeout_seconds": timeout_seconds,
                        "attempt": attempt + 1,
                        "error": str(exc),
                    },
                )
            except (HTTPError, URLError, OSError) as exc:
                logger.debug(
                    "pdf_head_check_failed",
                    extra={"url": url, "attempt": attempt + 1, "error": str(exc)},
                )
        return False

    def _should_check_pdf_content_type(
        self,
        pdf_url: str,
        anchor_text: str | None,
    ) -> bool:
        parsed_url = urlparse(pdf_url)
        lower_path = parsed_url.path.lower()
        lower_anchor_text = (anchor_text or "").lower()
        document_markers = {
            "download",
            "doc",
            "docs",
            "document",
            "documents",
            "file",
            "files",
            "form",
            "formular",
            "handbuch",
            "modulhandbuch",
            "ordnung",
            "pdf",
            "prüf",
            "pruef",
            "regulation",
        }

        return any(marker in lower_path or marker in lower_anchor_text for marker in document_markers)

    def _should_skip_raw_href(
        self,
        href: str,
    ) -> bool:
        normalized_href = href.strip().lower()

        return (
            not normalized_href
            or normalized_href.startswith("#")
            or normalized_href.startswith("mailto:")
            or normalized_href.startswith("tel:")
            or normalized_href.startswith("javascript:")
        )

    def _resolve_scope_config(
        self, seed_url: str, *, allowed_netloc: str | None = None
    ) -> ProjectCrawlConfig:
        if self.scope_config is None:
            raw_host = allowed_netloc or urlparse(seed_url).netloc
            host = urlparse(f"//{raw_host}").hostname
            if not host:
                raise ValueError("Unable to derive an allowed host for URL discovery")
            self.scope_config = ProjectCrawlConfig(
                allowed_hosts=(host.lower(),),
                respect_robots_txt=False,
            )
        return self.scope_config

    def _can_fetch_by_robots(
        self, url: str, *, timeout_seconds: int, retry_count: int
    ) -> bool:
        parsed = urlparse(url)
        origin = f"{parsed.scheme}://{parsed.netloc}"
        if origin not in self._robots_by_origin:
            robots_url = f"{origin}/robots.txt"
            parser = RobotFileParser()
            parser.set_url(robots_url)
            body: str | None = None
            for attempt in range(retry_count + 1):
                try:
                    request = Request(robots_url, headers={"User-Agent": self.user_agent})
                    with urlopen(request, timeout=timeout_seconds) as response:
                        body = response.read().decode("utf-8", errors="replace")
                    break
                except (HTTPError, URLError, TimeoutError, socket.timeout, OSError) as exc:
                    logger.debug(
                        "robots_fetch_failed",
                        extra={"url": robots_url, "attempt": attempt + 1, "error": str(exc)},
                    )
            if body is None:
                self._robots_by_origin[origin] = None
            else:
                parser.parse(body.splitlines())
                self._robots_by_origin[origin] = parser
        cached_parser = self._robots_by_origin[origin]
        return cached_parser is None or cached_parser.can_fetch(self.user_agent, url)

    def _first_words(self, text: str, limit: int) -> str:
        words = text.split()
        return " ".join(words[:limit])
