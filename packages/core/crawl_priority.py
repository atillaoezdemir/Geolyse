from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from urllib.parse import urldefrag, urljoin, urlparse, urlunparse

from packages.core.crawl_config import ProjectCrawlConfig, path_matches_prefix


class CrawlPriority(IntEnum):
    """Generic priorities; lower numeric values are processed first."""

    INCLUDED_PATH = 20
    ROOT_PAGE = 30
    SHALLOW_PAGE = 40
    DEEP_PAGE = 60
    PDF_DOCUMENT = 70
    FALLBACK = 100


@dataclass(frozen=True)
class UrlPriorityResult:
    normalized_url: str | None
    priority: CrawlPriority
    reason: str
    is_allowed: bool


def normalize_url_for_crawl(
    url: str,
    *,
    base_url: str | None = None,
    preserve_query: bool = False,
) -> str | None:
    value = url.strip()
    if not value:
        return None

    absolute_url = urljoin(base_url, value) if base_url else value
    without_fragment, _ = urldefrag(absolute_url)
    parsed_url = urlparse(without_fragment)
    if not parsed_url.scheme and not parsed_url.netloc:
        parsed_url = urlparse(f"https://{without_fragment}")

    scheme = (parsed_url.scheme or "https").lower()
    if scheme not in {"http", "https"} or not parsed_url.hostname:
        return None

    try:
        hostname = parsed_url.hostname.encode("idna").decode("ascii").lower().rstrip(".")
        port = parsed_url.port
    except (UnicodeError, ValueError):
        return None
    if port is None or (scheme == "http" and port == 80) or (scheme == "https" and port == 443):
        netloc = hostname
    else:
        netloc = f"{hostname}:{port}"

    path = parsed_url.path or ""
    if path in {"", "/"}:
        path = ""
    elif not preserve_query:
        path = path.rstrip("/")
        last_segment = path.rsplit("/", 1)[-1]
        if "." not in last_segment:
            path = f"{path}/"

    query = parsed_url.query if preserve_query else ""
    return urlunparse((scheme, netloc, path, "", query, ""))


def calculate_url_priority(
    url: str,
    config: ProjectCrawlConfig | None = None,
    *,
    discovery_depth: int = 0,
) -> UrlPriorityResult:
    normalized_url = normalize_url_for_crawl(url)
    if normalized_url is None:
        return UrlPriorityResult(None, CrawlPriority.FALLBACK, "malformed_url", False)

    parsed_url = urlparse(normalized_url)
    hostname = (parsed_url.hostname or "").lower()
    path = parsed_url.path or "/"

    if config is not None:
        if parsed_url.port is not None:
            return UrlPriorityResult(
                normalized_url, CrawlPriority.FALLBACK, "port_not_allowed", False
            )
        allowed_hosts = {host.lower() for host in config.allowed_hosts}
        if hostname not in allowed_hosts:
            return UrlPriorityResult(
                normalized_url, CrawlPriority.FALLBACK, "host_not_allowed", False
            )
        if any(path_matches_prefix(path, prefix) for prefix in config.exclude_path_prefixes):
            return UrlPriorityResult(normalized_url, CrawlPriority.FALLBACK, "path_excluded", False)
        if config.include_path_prefixes and not any(
            path_matches_prefix(path, prefix) for prefix in config.include_path_prefixes
        ):
            return UrlPriorityResult(
                normalized_url, CrawlPriority.FALLBACK, "path_not_included", False
            )

    priority, reason = _generic_priority(
        path=path,
        discovery_depth=discovery_depth,
        include_path_prefixes=config.include_path_prefixes if config else (),
    )
    return UrlPriorityResult(normalized_url, priority, reason, True)


def is_url_allowed_by_scope(url: str, config: ProjectCrawlConfig) -> bool:
    return calculate_url_priority(url=url, config=config).is_allowed


def is_url_host_allowed(url: str, config: ProjectCrawlConfig) -> bool:
    normalized_url = normalize_url_for_crawl(url)
    if normalized_url is None:
        return False
    parsed_url = urlparse(normalized_url)
    if parsed_url.port is not None:
        return False
    return (parsed_url.hostname or "").lower() in {
        host.lower() for host in config.allowed_hosts
    }


def _generic_priority(
    *,
    path: str,
    discovery_depth: int,
    include_path_prefixes: tuple[str, ...],
) -> tuple[CrawlPriority, str]:
    specific_prefixes = tuple(prefix for prefix in include_path_prefixes if prefix != "/")
    if any(path_matches_prefix(path, prefix) for prefix in specific_prefixes):
        return CrawlPriority.INCLUDED_PATH, "configured_include_path"
    if path in {"", "/"}:
        return CrawlPriority.ROOT_PAGE, "root_page"
    if path.lower().endswith(".pdf"):
        return CrawlPriority.PDF_DOCUMENT, "pdf_document"
    if discovery_depth <= 1 or len([part for part in path.split("/") if part]) <= 2:
        return CrawlPriority.SHALLOW_PAGE, "shallow_page"
    return CrawlPriority.DEEP_PAGE, "deep_page"
