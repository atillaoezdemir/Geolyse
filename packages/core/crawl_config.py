from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol
from urllib.parse import urlparse


DEFAULT_MAX_URLS = 200
DEFAULT_MAX_DEPTH = 4
DEFAULT_MAX_PDFS = 10
DEFAULT_MAX_PDFS_PER_PAGE = 3
DEFAULT_REQUEST_TIMEOUT_SECONDS = 10
DEFAULT_RETRY_COUNT = 2
DEFAULT_CONCURRENCY_LIMIT = 5


class ProjectCrawlSettings(Protocol):
    domain: str
    allowed_hosts: list[str]
    include_path_prefixes: list[str]
    exclude_path_prefixes: list[str]
    max_urls: int
    max_depth: int
    max_pdfs: int
    max_pdfs_per_page: int
    respect_robots_txt: bool
    request_timeout: int
    retry_count: int
    concurrency_limit: int


@dataclass(frozen=True)
class ProjectCrawlConfig:
    allowed_hosts: tuple[str, ...]
    include_path_prefixes: tuple[str, ...] = ("/",)
    exclude_path_prefixes: tuple[str, ...] = ()
    max_urls: int = DEFAULT_MAX_URLS
    max_depth: int = DEFAULT_MAX_DEPTH
    max_pdfs: int = DEFAULT_MAX_PDFS
    max_pdfs_per_page: int = DEFAULT_MAX_PDFS_PER_PAGE
    respect_robots_txt: bool = True
    request_timeout: int = DEFAULT_REQUEST_TIMEOUT_SECONDS
    retry_count: int = DEFAULT_RETRY_COUNT
    concurrency_limit: int = DEFAULT_CONCURRENCY_LIMIT

    @classmethod
    def from_project(cls, project: ProjectCrawlSettings) -> ProjectCrawlConfig:
        allowed_hosts = project.allowed_hosts or [project.domain]
        return cls(
            allowed_hosts=tuple(normalize_allowed_host(host) for host in allowed_hosts),
            include_path_prefixes=tuple(
                normalize_path_prefix(prefix)
                for prefix in (project.include_path_prefixes or ["/"])
            ),
            exclude_path_prefixes=tuple(
                normalize_path_prefix(prefix) for prefix in project.exclude_path_prefixes or []
            ),
            max_urls=project.max_urls or DEFAULT_MAX_URLS,
            max_depth=project.max_depth if project.max_depth is not None else DEFAULT_MAX_DEPTH,
            max_pdfs=project.max_pdfs if project.max_pdfs is not None else DEFAULT_MAX_PDFS,
            max_pdfs_per_page=(
                project.max_pdfs_per_page
                if project.max_pdfs_per_page is not None
                else DEFAULT_MAX_PDFS_PER_PAGE
            ),
            respect_robots_txt=project.respect_robots_txt,
            request_timeout=project.request_timeout or DEFAULT_REQUEST_TIMEOUT_SECONDS,
            retry_count=(
                project.retry_count if project.retry_count is not None else DEFAULT_RETRY_COUNT
            ),
            concurrency_limit=project.concurrency_limit or DEFAULT_CONCURRENCY_LIMIT,
        )


def normalize_allowed_host(value: str) -> str:
    candidate = value.strip().lower().rstrip(".")
    if not candidate:
        raise ValueError("allowed host must not be blank")
    if "://" in candidate or any(char in candidate for char in "/?#@"):
        raise ValueError("allowed hosts must contain hostnames, not URLs or paths")

    parsed = urlparse(f"//{candidate}")
    if not parsed.hostname or parsed.port not in {None, 80, 443}:
        raise ValueError("allowed host must be a hostname with no non-default port")
    return parsed.hostname.encode("idna").decode("ascii").lower().rstrip(".")


def normalize_path_prefix(value: str) -> str:
    candidate = value.strip()
    if not candidate:
        raise ValueError("path prefix must not be blank")
    if not candidate.startswith("/"):
        raise ValueError("path prefixes must start with '/'")

    parsed = urlparse(candidate)
    if parsed.scheme or parsed.netloc or parsed.query or parsed.fragment:
        raise ValueError("path prefixes must not contain a URL, query, or fragment")
    return _normalize_path(parsed.path)


def path_matches_prefix(path: str, prefix: str) -> bool:
    normalized_path = _normalize_path(path)
    normalized_prefix = normalize_path_prefix(prefix)
    if normalized_prefix == "/":
        return True
    return normalized_path == normalized_prefix or normalized_path.startswith(
        f"{normalized_prefix}/"
    )


def _normalize_path(path: str) -> str:
    candidate = path.strip() or "/"
    if not candidate.startswith("/"):
        candidate = f"/{candidate}"
    return candidate.rstrip("/") or "/"
