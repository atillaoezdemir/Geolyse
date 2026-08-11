from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from urllib.parse import urldefrag, urljoin, urlparse, urlunparse


class CrawlPriority(IntEnum):
    """Lower numeric values are processed before higher numeric values."""

    FIW_STUDY_PROGRAMS = 10
    THWS_PROSPECTIVE_STUDENTS = 20
    FIW_GENERAL = 30
    THWS_GENERAL = 40
    FALLBACK = 100


@dataclass(frozen=True)
class CrawlPriorityRule:
    hostname: str
    path_prefix: str
    priority: CrawlPriority
    reason: str


@dataclass(frozen=True)
class CrawlScopeConfig:
    allowed_domains: tuple[str, ...]
    priority_rules: tuple[CrawlPriorityRule, ...]
    fallback_priority: CrawlPriority = CrawlPriority.FALLBACK
    fallback_reason: str = "fallback"
    canonical_https_hosts: tuple[str, ...] = ("www.thws.de", "thws.de", "fiw.thws.de")


@dataclass(frozen=True)
class UrlPriorityResult:
    normalized_url: str | None
    priority: CrawlPriority
    reason: str
    is_allowed: bool


DEFAULT_THWS_CRAWL_SCOPE = CrawlScopeConfig(
    allowed_domains=("www.thws.de", "fiw.thws.de", "thws.de"),
    priority_rules=(
        CrawlPriorityRule(
            hostname="fiw.thws.de",
            path_prefix="/studienangebot/",
            priority=CrawlPriority.FIW_STUDY_PROGRAMS,
            reason="fiw_study_programs",
        ),
        CrawlPriorityRule(
            hostname="www.thws.de",
            path_prefix="/studieninteressierte/",
            priority=CrawlPriority.THWS_PROSPECTIVE_STUDENTS,
            reason="thws_prospective_students",
        ),
        CrawlPriorityRule(
            hostname="fiw.thws.de",
            path_prefix="/",
            priority=CrawlPriority.FIW_GENERAL,
            reason="fiw_general",
        ),
        CrawlPriorityRule(
            hostname="www.thws.de",
            path_prefix="/",
            priority=CrawlPriority.THWS_GENERAL,
            reason="thws_general",
        ),
    ),
)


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
    netloc = parsed_url.netloc.lower()

    if not netloc:
        return None

    if netloc == "thws.de":
        netloc = "www.thws.de"

    if scheme == "http" and netloc in DEFAULT_THWS_CRAWL_SCOPE.canonical_https_hosts:
        scheme = "https"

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
    config: CrawlScopeConfig = DEFAULT_THWS_CRAWL_SCOPE,
) -> UrlPriorityResult:
    normalized_url = normalize_url_for_crawl(url)

    if normalized_url is None:
        return UrlPriorityResult(
            normalized_url=None,
            priority=config.fallback_priority,
            reason="malformed_url",
            is_allowed=False,
        )

    parsed_url = urlparse(normalized_url)
    hostname = (parsed_url.hostname or "").lower()
    normalized_allowed_domains = {domain.lower() for domain in config.allowed_domains}
    is_allowed = hostname in normalized_allowed_domains

    for rule in config.priority_rules:
        if hostname != rule.hostname.lower():
            continue

        if _path_matches_prefix(path=parsed_url.path or "/", prefix=rule.path_prefix):
            return UrlPriorityResult(
                normalized_url=normalized_url,
                priority=rule.priority,
                reason=rule.reason,
                is_allowed=is_allowed,
            )

    return UrlPriorityResult(
        normalized_url=normalized_url,
        priority=config.fallback_priority,
        reason=config.fallback_reason,
        is_allowed=is_allowed,
    )


def is_url_allowed_by_scope(
    url: str,
    config: CrawlScopeConfig = DEFAULT_THWS_CRAWL_SCOPE,
) -> bool:
    return calculate_url_priority(url=url, config=config).is_allowed


def _path_matches_prefix(
    path: str,
    prefix: str,
) -> bool:
    normalized_path = _normalize_path(path)
    normalized_prefix = _normalize_path(prefix)

    if normalized_prefix == "/":
        return True

    return normalized_path == normalized_prefix or normalized_path.startswith(
        f"{normalized_prefix}/",
    )


def _normalize_path(
    path: str,
) -> str:
    stripped_path = (path or "/").strip()

    if not stripped_path.startswith("/"):
        stripped_path = f"/{stripped_path}"

    return stripped_path.rstrip("/") or "/"
