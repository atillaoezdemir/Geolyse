from __future__ import annotations

import logging
import sys
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import datetime
from logging import Logger, LoggerAdapter
from typing import Any
from urllib.parse import urlparse
from uuid import UUID

from prefect import flow, get_run_logger
from sqlalchemy.orm import Session

from packages.core.crawl_config import ProjectCrawlConfig
from packages.core.crawl_priority import (
    calculate_url_priority,
    is_url_host_allowed,
    normalize_url_for_crawl,
)
from flows.sitemap.pdf_document_service import (
    FailedPdfFetch,
    ParsedPdfDocument,
    PdfDocumentService,
    derive_pdf_file_name,
)
from flows.sitemap.service import SitemapService
from flows.sitemap.url_discovery_service import DiscoveredPdfLink, UrlDiscoveryService
from infra.db.session import get_session
from packages.core.db.models.PdfDocument import PdfDocument
from packages.core.db.models.URL import URL
from packages.core.db.repositories.PdfDocumentRepository import (
    PdfDocumentRepository,
    is_successfully_parsed_pdf_document,
)
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLRepository import URLRepository
from packages.core.logging import get_logger
from packages.core.logging.formatter import JsonFormatter


DEFAULT_PROCESS_PDFS = True
PDF_LOG_PREVIEW_LIMIT = 10

logger = get_logger(__name__)


@dataclass
class PdfProcessingSummary:
    discovered_pdf_count: int = 0
    upserted_pdf_count: int = 0
    processed_pdf_count: int = 0
    parsed_pdf_count: int = 0
    failed_pdf_count: int = 0
    skipped_pdf_count: int = 0
    skipped_already_parsed_count: int = 0
    skipped_due_to_limit_count: int = 0


@dataclass(frozen=True)
class _PrioritizedSitemapEntry:
    entry: dict[str, Any]
    normalized_url: str
    priority: int
    priority_reason: str
    discovery_order: int


@flow(name="sitemap-flow")
def sitemap_flow(
    project_id: UUID,
    sitemap_url: str | None = None,
    seed_url: str | None = None,
    max_discovered_urls: int | None = None,
    process_pdfs: bool = DEFAULT_PROCESS_PDFS,
    max_pdf_documents: int | None = None,
    max_pdfs_per_page: int | None = None,
    verbose_pdf_logging: bool = False,
) -> dict[str, int]:
    _ensure_application_logging_configured(verbose_pdf_logging=verbose_pdf_logging)
    flow_logger = _get_flow_logger()
    resolved_project_id = project_id

    with get_session() as session:
        project = ProjectRepository.find_by_id(
            session=session,
            entity_id=resolved_project_id,
        )

        if project is None:
            raise ValueError(f"Project not found: {resolved_project_id}")

        crawl_config = ProjectCrawlConfig.from_project(project)
        resolved_sitemap_url = sitemap_url if sitemap_url is not None else project.sitemap_url
        resolved_seed_url = seed_url or project.website_url or project.base_url
        resolved_max_urls = max_discovered_urls or crawl_config.max_urls
        resolved_max_pdfs = (
            crawl_config.max_pdfs if max_pdf_documents is None else max_pdf_documents
        )
        resolved_max_pdfs_per_page = (
            crawl_config.max_pdfs_per_page
            if max_pdfs_per_page is None
            else max_pdfs_per_page
        )

        flow_logger.info(
            "sitemap_flow_started",
            extra={
                "project_id": str(resolved_project_id),
                "sitemap_url": resolved_sitemap_url,
                "seed_url": resolved_seed_url,
                "allowed_hosts": crawl_config.allowed_hosts,
                "max_discovered_urls": resolved_max_urls,
                "max_depth": crawl_config.max_depth,
                "process_pdfs": process_pdfs,
                "max_pdf_documents": resolved_max_pdfs,
                "max_pdfs_per_page": resolved_max_pdfs_per_page,
                "request_timeout": crawl_config.request_timeout,
                "retry_count": crawl_config.retry_count,
                "concurrency_limit": crawl_config.concurrency_limit,
                "respect_robots_txt": crawl_config.respect_robots_txt,
                "verbose_pdf_logging": verbose_pdf_logging,
            },
        )

        sitemap_entries = _fetch_sitemap_entries(
            sitemap_url=resolved_sitemap_url,
            crawl_config=crawl_config,
        )

        if sitemap_entries:
            flow_logger.info("Fetched %d URLs from sitemap", len(sitemap_entries))
            page_urls: list[str] = []
            source_pages_by_url: dict[str, URL] = {}

            filtered_sitemap_entries = _filter_sitemap_entries(
                sitemap_entries=sitemap_entries,
                crawl_config=crawl_config,
            )

            if len(filtered_sitemap_entries) != len(sitemap_entries):
                flow_logger.info(
                    "Filtered sitemap URLs from %d to %d entries",
                    len(sitemap_entries),
                    len(filtered_sitemap_entries),
                )

            prioritized_sitemap_entries = _prioritize_sitemap_entries(
                filtered_sitemap_entries,
                crawl_config=crawl_config,
            )
            limited_sitemap_entries = [
                prioritized_entry.entry
                for prioritized_entry in prioritized_sitemap_entries[:resolved_max_urls]
            ]

            if len(filtered_sitemap_entries) > len(limited_sitemap_entries):
                flow_logger.info(
                    "Limiting sitemap URLs from %d to %d entries",
                    len(filtered_sitemap_entries),
                    len(limited_sitemap_entries),
                )

            for entry in limited_sitemap_entries:
                url_obj = URLRepository.upsert(
                    session=session,
                    project_id=resolved_project_id,
                    url=str(entry["url"]),
                    lastmod=_parse_lastmod(entry.get("lastmod")),
                )
                page_urls.append(url_obj.url)
                source_pages_by_url[url_obj.url] = url_obj

            discovery_service = UrlDiscoveryService(scope_config=crawl_config)
            pdf_links_by_page_url = discovery_service.discover_pdf_links_for_pages(
                page_urls=page_urls,
                timeout_seconds=crawl_config.request_timeout,
                pdf_head_timeout_seconds=min(crawl_config.request_timeout, 5),
                retry_count=crawl_config.retry_count,
                respect_robots_txt=crawl_config.respect_robots_txt,
                max_pdfs_per_page=resolved_max_pdfs_per_page,
                max_pdfs=resolved_max_pdfs,
                project_id=str(resolved_project_id),
            )
            _log_page_pdf_links_found(
                logger=flow_logger,
                project_id=resolved_project_id,
                source_pages_by_url=source_pages_by_url,
                h1_by_page_url={},
                pdf_links_by_page_url=pdf_links_by_page_url,
            )
            summary = _process_discovered_pdf_links(
                session=session,
                logger=flow_logger,
                project_id=resolved_project_id,
                source_pages_by_url=source_pages_by_url,
                pdf_links=[
                    pdf_link
                    for pdf_links in pdf_links_by_page_url.values()
                    for pdf_link in pdf_links
                ],
                process_pdfs=process_pdfs,
                max_pdf_documents=resolved_max_pdfs,
                max_pdfs_per_page=resolved_max_pdfs_per_page,
                request_timeout=crawl_config.request_timeout,
                retry_count=crawl_config.retry_count,
                crawl_config=crawl_config,
                verbose_pdf_logging=verbose_pdf_logging,
            )
            _log_pdf_processing_summary(
                logger=flow_logger,
                project_id=resolved_project_id,
                summary=summary,
                max_pdf_documents=resolved_max_pdfs,
                max_pdfs_per_page=resolved_max_pdfs_per_page,
            )

            flow_logger.info("Upserted %d sitemap URLs", len(limited_sitemap_entries))
            _log_sitemap_flow_completed(
                logger=flow_logger,
                project_id=resolved_project_id,
                processed_html_page_count=len(limited_sitemap_entries),
                summary=summary,
            )
            return _summary_to_metrics(
                discovered_url_count=len(limited_sitemap_entries),
                summary=summary,
            )

        flow_logger.info(
            "No sitemap configured/found. Falling back to internal link discovery.",
        )

        discovery_service = UrlDiscoveryService(scope_config=crawl_config)
        discovered_pages = discovery_service.discover_without_sitemap(
            seed_url=resolved_seed_url,
            max_urls=resolved_max_urls,
            max_depth=crawl_config.max_depth,
            timeout_seconds=crawl_config.request_timeout,
            pdf_head_timeout_seconds=min(crawl_config.request_timeout, 5),
            retry_count=crawl_config.retry_count,
            respect_robots_txt=crawl_config.respect_robots_txt,
            max_pdfs=resolved_max_pdfs,
            max_pdfs_per_page=resolved_max_pdfs_per_page,
            project_id=str(resolved_project_id),
        )

        flow_logger.info("Discovered %d URLs without sitemap", len(discovered_pages))

        for page in discovered_pages[:20]:
            flow_logger.debug(
                "internal_discovery_url_discovered",
                extra={"project_id": str(resolved_project_id), "page_url": page.url},
            )

        fallback_source_pages_by_url: dict[str, URL] = {}

        for page in discovered_pages:
            url_obj = URLRepository.upsert(
                session=session,
                project_id=resolved_project_id,
                url=page.url,
                lastmod=_parse_lastmod(page.lastmod),
                force_pending=True,
            )
            fallback_source_pages_by_url[url_obj.url] = url_obj

        _log_page_pdf_links_found(
            logger=flow_logger,
            project_id=resolved_project_id,
            source_pages_by_url=fallback_source_pages_by_url,
            h1_by_page_url={page.url: page.h1 for page in discovered_pages},
            pdf_links_by_page_url={
                page.url: list(page.pdf_links) for page in discovered_pages if page.pdf_links
            },
        )
        summary = _process_discovered_pdf_links(
            session=session,
            logger=flow_logger,
            project_id=resolved_project_id,
            source_pages_by_url=fallback_source_pages_by_url,
            pdf_links=[pdf_link for page in discovered_pages for pdf_link in page.pdf_links],
            process_pdfs=process_pdfs,
            max_pdf_documents=resolved_max_pdfs,
            max_pdfs_per_page=resolved_max_pdfs_per_page,
            request_timeout=crawl_config.request_timeout,
            retry_count=crawl_config.retry_count,
            crawl_config=crawl_config,
            verbose_pdf_logging=verbose_pdf_logging,
        )
        _log_pdf_processing_summary(
            logger=flow_logger,
            project_id=resolved_project_id,
            summary=summary,
            max_pdf_documents=resolved_max_pdfs,
            max_pdfs_per_page=resolved_max_pdfs_per_page,
        )

        flow_logger.info("Upserted %d discovered URLs", len(discovered_pages))
        _log_sitemap_flow_completed(
            logger=flow_logger,
            project_id=resolved_project_id,
            processed_html_page_count=len(discovered_pages),
            summary=summary,
        )
        return _summary_to_metrics(
            discovered_url_count=len(discovered_pages),
            summary=summary,
        )


@flow(name="pdf-processing-flow")
def pdf_processing_flow(
    project_id: UUID,
    seed_url: str | None = None,
    max_pdf_documents: int | None = None,
    max_pdfs_per_page: int | None = None,
    verbose_pdf_logging: bool = False,
) -> dict[str, int]:
    _ensure_application_logging_configured(verbose_pdf_logging=verbose_pdf_logging)
    flow_logger = _get_flow_logger()
    flow_logger.info(
        "pdf_processing_flow_started",
        extra={
            "project_id": str(project_id),
            "seed_url": seed_url,
            "max_pdf_documents": max_pdf_documents,
            "max_pdfs_per_page": max_pdfs_per_page,
            "verbose_pdf_logging": verbose_pdf_logging,
        },
    )
    with get_session() as session:
        project = ProjectRepository.find_by_id(session=session, entity_id=project_id)
        if project is None:
            raise ValueError(f"Project not found: {project_id}")

        crawl_config = ProjectCrawlConfig.from_project(project)
        resolved_max_pdfs = (
            crawl_config.max_pdfs if max_pdf_documents is None else max_pdf_documents
        )
        resolved_max_pdfs_per_page = (
            crawl_config.max_pdfs_per_page
            if max_pdfs_per_page is None
            else max_pdfs_per_page
        )
        source_pages = URLRepository.find_by_project(session=session, project_id=project_id)
        source_pages_by_url = {source_page.url: source_page for source_page in source_pages}
        discovery_service = UrlDiscoveryService(scope_config=crawl_config)
        pdf_links_by_page_url = discovery_service.discover_pdf_links_for_pages(
            page_urls=list(source_pages_by_url),
            timeout_seconds=crawl_config.request_timeout,
            pdf_head_timeout_seconds=min(crawl_config.request_timeout, 5),
            retry_count=crawl_config.retry_count,
            respect_robots_txt=crawl_config.respect_robots_txt,
            max_pdfs_per_page=resolved_max_pdfs_per_page,
            max_pdfs=resolved_max_pdfs,
            project_id=str(project_id),
        )
        summary = _process_discovered_pdf_links(
            session=session,
            logger=flow_logger,
            project_id=project_id,
            source_pages_by_url=source_pages_by_url,
            pdf_links=[
                pdf_link for pdf_links in pdf_links_by_page_url.values() for pdf_link in pdf_links
            ],
            process_pdfs=True,
            max_pdf_documents=resolved_max_pdfs,
            max_pdfs_per_page=resolved_max_pdfs_per_page,
            request_timeout=crawl_config.request_timeout,
            retry_count=crawl_config.retry_count,
            crawl_config=crawl_config,
            verbose_pdf_logging=verbose_pdf_logging,
        )
        _log_pdf_processing_summary(
            logger=flow_logger,
            project_id=project_id,
            summary=summary,
            max_pdf_documents=resolved_max_pdfs,
            max_pdfs_per_page=resolved_max_pdfs_per_page,
        )
        metrics = _summary_to_metrics(discovered_url_count=0, summary=summary)
        flow_logger.info(
            "pdf_processing_flow_completed",
            extra={"project_id": str(project_id), **metrics},
        )
        return metrics


def _summary_to_metrics(
    discovered_url_count: int,
    summary: PdfProcessingSummary,
) -> dict[str, int]:
    return {
        "discovered_url_count": discovered_url_count,
        "discovered_pdf_count": summary.discovered_pdf_count,
        "processed_pdf_count": summary.processed_pdf_count,
        "parsed_pdf_count": summary.parsed_pdf_count,
        "failed_pdf_count": summary.failed_pdf_count,
        "skipped_pdf_count": summary.skipped_pdf_count,
    }


def _ensure_application_logging_configured(verbose_pdf_logging: bool) -> None:
    flows_logger = logging.getLogger("flows")
    log_level = logging.DEBUG if verbose_pdf_logging else logging.INFO

    for handler in flows_logger.handlers:
        if getattr(handler, "_geolyse_stdout_handler", False):
            handler.setLevel(log_level)
            flows_logger.setLevel(log_level)
            return

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JsonFormatter())
    handler.setLevel(log_level)
    setattr(handler, "_geolyse_stdout_handler", True)

    flows_logger.addHandler(handler)
    flows_logger.setLevel(log_level)
    flows_logger.propagate = True


def _get_flow_logger() -> Logger | LoggerAdapter[Any]:
    try:
        return get_run_logger()
    except RuntimeError:
        # Flow functions are also called through `.fn` in focused unit tests and local tools.
        return logger


def _fetch_sitemap_entries(
    sitemap_url: str | None,
    crawl_config: ProjectCrawlConfig,
) -> list[dict[str, Any]]:
    if sitemap_url is None or not sitemap_url.strip():
        return []

    sitemap_service = SitemapService(
        timeout_seconds=crawl_config.request_timeout,
        retry_count=crawl_config.retry_count,
    )

    try:
        return sitemap_service.fetch_all(
            sitemap_url,
            is_url_allowed=lambda url: is_url_host_allowed(url, crawl_config),
        )
    except Exception:
        return []


def _parse_lastmod(value: Any) -> datetime | None:
    if value is None:
        return None

    if isinstance(value, datetime):
        return value

    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None

    return None


def _filter_sitemap_entries(
    sitemap_entries: list[dict[str, Any]],
    crawl_config: ProjectCrawlConfig,
) -> list[dict[str, Any]]:
    filtered_entries: list[dict[str, Any]] = []

    for entry in sitemap_entries:
        url = str(entry.get("url", "")).strip()

        if not url:
            continue

        scope_result = calculate_url_priority(url, config=crawl_config)
        if not scope_result.is_allowed:
            logger.debug(
                "url_rejected_by_scope",
                extra={"url": url, "reason": scope_result.reason, "source": "sitemap"},
            )
            continue

        filtered_entries.append(entry)

    return filtered_entries


def _prioritize_sitemap_entries(
    sitemap_entries: list[dict[str, Any]],
    crawl_config: ProjectCrawlConfig,
) -> list[_PrioritizedSitemapEntry]:
    prioritized_entries: list[_PrioritizedSitemapEntry] = []

    for discovery_order, entry in enumerate(sitemap_entries):
        raw_url = str(entry.get("url", "")).strip()

        if not raw_url:
            continue

        priority_result = calculate_url_priority(raw_url, config=crawl_config)

        if priority_result.normalized_url is None or not priority_result.is_allowed:
            continue

        prioritized_entries.append(
            _PrioritizedSitemapEntry(
                entry=entry,
                normalized_url=priority_result.normalized_url,
                priority=int(priority_result.priority),
                priority_reason=priority_result.reason,
                discovery_order=discovery_order,
            )
        )
        logger.debug(
            "url_prioritized",
            extra={
                "url": priority_result.normalized_url,
                "priority": int(priority_result.priority),
                "priority_reason": priority_result.reason,
                "discovery_depth": 0,
                "source_url": None,
            },
        )

    return sorted(
        prioritized_entries,
        key=lambda prioritized_entry: (
            prioritized_entry.priority,
            0,
            prioritized_entry.discovery_order,
        ),
    )


def _prioritize_pdf_links(
    pdf_links: list[DiscoveredPdfLink],
    crawl_config: ProjectCrawlConfig,
) -> list[DiscoveredPdfLink]:
    best_pdf_links_by_url: dict[str, tuple[DiscoveredPdfLink, int]] = {}

    for discovery_order, pdf_link in enumerate(pdf_links):
        normalized_pdf_url = normalize_url_for_crawl(
            pdf_link.pdf_url,
            preserve_query=True,
        )

        if normalized_pdf_url is None:
            continue

        source_priority_result = calculate_url_priority(
            pdf_link.source_page_url,
            config=crawl_config,
            discovery_depth=pdf_link.discovery_depth,
        )
        source_priority = min(
            pdf_link.source_priority,
            int(source_priority_result.priority),
        )
        source_priority_reason = (
            source_priority_result.reason
            if int(source_priority_result.priority) <= pdf_link.source_priority
            else pdf_link.source_priority_reason
        )
        prioritized_pdf_link = replace(
            pdf_link,
            pdf_url=normalized_pdf_url,
            source_priority=source_priority,
            source_priority_reason=source_priority_reason,
        )
        existing = best_pdf_links_by_url.get(normalized_pdf_url)
        priority_key = (
            prioritized_pdf_link.source_priority,
            prioritized_pdf_link.discovery_depth,
            discovery_order,
        )

        if existing is None:
            best_pdf_links_by_url[normalized_pdf_url] = (prioritized_pdf_link, discovery_order)
            continue

        existing_link, existing_discovery_order = existing
        existing_key = (
            existing_link.source_priority,
            existing_link.discovery_depth,
            existing_discovery_order,
        )

        if priority_key < existing_key:
            best_pdf_links_by_url[normalized_pdf_url] = (prioritized_pdf_link, discovery_order)

    return [
        pdf_link
        for pdf_link, _ in sorted(
            best_pdf_links_by_url.values(),
            key=lambda item: (
                item[0].source_priority,
                item[0].discovery_depth,
                item[1],
            ),
        )
    ]


def _process_discovered_pdf_links(
    session: Session,
    logger: Logger | LoggerAdapter[Any],
    project_id: UUID,
    source_pages_by_url: dict[str, URL],
    pdf_links: list[DiscoveredPdfLink],
    process_pdfs: bool,
    max_pdf_documents: int | None,
    max_pdfs_per_page: int | None,
    request_timeout: int = 20,
    retry_count: int = 0,
    crawl_config: ProjectCrawlConfig | None = None,
    verbose_pdf_logging: bool = False,
) -> PdfProcessingSummary:
    if crawl_config is None:
        first_host = urlparse(pdf_links[0].source_page_url).hostname if pdf_links else "localhost"
        crawl_config = ProjectCrawlConfig(
            allowed_hosts=(first_host or "localhost",),
            respect_robots_txt=False,
        )
    prioritized_pdf_links = _prioritize_pdf_links(pdf_links, crawl_config=crawl_config)
    summary = PdfProcessingSummary(
        discovered_pdf_count=len(prioritized_pdf_links),
    )

    if not process_pdfs:
        summary.skipped_pdf_count = summary.discovered_pdf_count
        return summary

    logger.info(
        "pdf_processing_started",
        extra={
            "project_id": str(project_id),
            "discovered_pdf_count": summary.discovered_pdf_count,
            "max_pdf_documents": max_pdf_documents,
            "max_pdfs_per_page": max_pdfs_per_page,
        },
    )

    pdf_service = PdfDocumentService(
        timeout_seconds=request_timeout,
        retry_count=retry_count,
        allowed_hosts=crawl_config.allowed_hosts,
    )
    processed_pdf_urls: set[str] = set()
    processed_pdf_count_by_page_url: dict[str, int] = {}

    for pdf_link in prioritized_pdf_links:
        if pdf_link.pdf_url in processed_pdf_urls:
            summary.skipped_pdf_count += 1
            continue

        if max_pdf_documents is not None and summary.processed_pdf_count >= max_pdf_documents:
            summary.skipped_pdf_count += 1
            summary.skipped_due_to_limit_count += 1
            _log_pdf_detail(
                logger=logger,
                verbose_pdf_logging=verbose_pdf_logging,
                event_name="pdf_skipped_due_to_limit",
                extra={
                    "project_id": str(project_id),
                    "source_page_url": pdf_link.source_page_url,
                    "pdf_url": pdf_link.pdf_url,
                    "anchor_text": pdf_link.anchor_text,
                    "max_pdf_documents": max_pdf_documents,
                    "max_pdfs_per_page": max_pdfs_per_page,
                    "priority": pdf_link.source_priority,
                    "priority_reason": pdf_link.source_priority_reason,
                },
            )
            continue

        processed_pdf_urls.add(pdf_link.pdf_url)

        try:
            source_page = source_pages_by_url.get(pdf_link.source_page_url)

            if source_page is None:
                source_page = URLRepository.find_by_project_and_url(
                    session=session,
                    project_id=project_id,
                    url=pdf_link.source_page_url,
                )

            source_page_id = _source_page_id(source_page)

            pdf_document = PdfDocumentRepository.upsert_discovered(
                session=session,
                project_id=project_id,
                source_page_id=source_page_id,
                source_page_url=pdf_link.source_page_url,
                pdf_url=pdf_link.pdf_url,
                anchor_text=pdf_link.anchor_text,
            )
            summary.upserted_pdf_count += 1

            _log_pdf_detail(
                logger=logger,
                verbose_pdf_logging=verbose_pdf_logging,
                event_name="pdf_link_discovered",
                extra={
                    "project_id": str(project_id),
                    "source_page_url": pdf_link.source_page_url,
                    "source_page_id": str(source_page_id) if source_page_id else None,
                    "pdf_url": pdf_link.pdf_url,
                    "anchor_text": pdf_link.anchor_text,
                    "priority": pdf_link.source_priority,
                    "priority_reason": f"inherited_from_{pdf_link.source_priority_reason}",
                },
            )
            _log_pdf_detail(
                logger=logger,
                verbose_pdf_logging=verbose_pdf_logging,
                event_name="pdf_upserted",
                extra={
                    "project_id": str(project_id),
                    "pdf_document_id": str(pdf_document.id),
                    "source_page_url": pdf_link.source_page_url,
                    "source_page_id": str(source_page_id) if source_page_id else None,
                    "pdf_url": pdf_link.pdf_url,
                    "anchor_text": pdf_link.anchor_text,
                    "priority": pdf_link.source_priority,
                    "priority_reason": f"inherited_from_{pdf_link.source_priority_reason}",
                },
            )

            if is_successfully_parsed_pdf_document(pdf_document):
                summary.skipped_pdf_count += 1
                summary.skipped_already_parsed_count += 1
                _log_pdf_detail(
                    logger=logger,
                    verbose_pdf_logging=verbose_pdf_logging,
                    event_name="pdf_skipped_already_parsed",
                    extra={
                        "project_id": str(project_id),
                        "source_page_url": pdf_link.source_page_url,
                        "source_page_id": str(source_page_id) if source_page_id else None,
                        "pdf_url": pdf_link.pdf_url,
                        "file_name": pdf_document.file_name,
                        "anchor_text": pdf_link.anchor_text,
                        "priority": pdf_link.source_priority,
                        "priority_reason": f"inherited_from_{pdf_link.source_priority_reason}",
                    },
                )
                continue

            page_pdf_count = processed_pdf_count_by_page_url.get(pdf_link.source_page_url, 0)

            if max_pdfs_per_page is not None and page_pdf_count >= max_pdfs_per_page:
                summary.skipped_pdf_count += 1
                summary.skipped_due_to_limit_count += 1
                _log_pdf_detail(
                    logger=logger,
                    verbose_pdf_logging=verbose_pdf_logging,
                    event_name="pdf_skipped_due_to_limit",
                    extra={
                        "project_id": str(project_id),
                        "source_page_url": pdf_link.source_page_url,
                        "source_page_id": str(source_page_id) if source_page_id else None,
                        "pdf_url": pdf_link.pdf_url,
                        "file_name": pdf_document.file_name,
                        "anchor_text": pdf_link.anchor_text,
                        "max_pdf_documents": max_pdf_documents,
                        "max_pdfs_per_page": max_pdfs_per_page,
                        "priority": pdf_link.source_priority,
                        "priority_reason": f"inherited_from_{pdf_link.source_priority_reason}",
                    },
                )
                continue

            processed_pdf_count_by_page_url[pdf_link.source_page_url] = page_pdf_count + 1
            summary.processed_pdf_count += 1
            _log_pdf_detail(
                logger=logger,
                verbose_pdf_logging=verbose_pdf_logging,
                event_name="pdf_fetch_started",
                extra={
                    "project_id": str(project_id),
                    "source_page_url": pdf_link.source_page_url,
                    "source_page_id": str(source_page_id) if source_page_id else None,
                    "pdf_url": pdf_link.pdf_url,
                    "file_name": pdf_document.file_name,
                    "anchor_text": pdf_link.anchor_text,
                    "priority": pdf_link.source_priority,
                    "priority_reason": f"inherited_from_{pdf_link.source_priority_reason}",
                },
            )

            fetch_result = pdf_service.fetch_and_parse(pdf_link.pdf_url)

            if isinstance(fetch_result, ParsedPdfDocument):
                PdfDocumentRepository.store_success(
                    pdf_document=pdf_document,
                    file_name=fetch_result.file_name,
                    status_code=fetch_result.status_code,
                    content_type=fetch_result.content_type,
                    content_length=fetch_result.content_length,
                    content_hash=fetch_result.content_hash,
                    title=fetch_result.title,
                    extracted_text=fetch_result.extracted_text,
                    first_500_words=fetch_result.first_500_words,
                    fetched_at=fetch_result.fetched_at,
                )
                summary.parsed_pdf_count += 1
                _log_pdf_detail(
                    logger=logger,
                    verbose_pdf_logging=verbose_pdf_logging,
                    event_name="pdf_parsed_successfully",
                    extra={
                        "project_id": str(project_id),
                        "source_page_url": pdf_link.source_page_url,
                        "source_page_id": str(source_page_id) if source_page_id else None,
                        "pdf_url": fetch_result.pdf_url,
                        "file_name": fetch_result.file_name,
                        "content_hash": fetch_result.content_hash,
                        "content_length": fetch_result.content_length,
                        "text_length": len(fetch_result.extracted_text),
                    },
                )
                continue

            _store_failed_pdf_fetch(
                logger=logger,
                pdf_document=pdf_document,
                fetch_result=fetch_result,
                project_id=project_id,
                source_page_url=pdf_link.source_page_url,
                source_page_id=source_page_id,
                anchor_text=pdf_link.anchor_text,
            )
            summary.failed_pdf_count += 1
        except Exception as exc:
            summary.failed_pdf_count += 1
            logger.warning(
                "pdf_processing_failed",
                extra={
                    "project_id": str(project_id),
                    "source_page_url": pdf_link.source_page_url,
                    "pdf_url": pdf_link.pdf_url,
                    "anchor_text": pdf_link.anchor_text,
                    "error_type": type(exc).__name__,
                    "error_message": str(exc),
                },
            )

    return summary


def _store_failed_pdf_fetch(
    logger: Logger | LoggerAdapter[Any],
    pdf_document: PdfDocument,
    fetch_result: FailedPdfFetch,
    project_id: UUID,
    source_page_url: str,
    source_page_id: UUID | None,
    anchor_text: str | None,
) -> None:
    PdfDocumentRepository.store_failure(
        pdf_document=pdf_document,
        status_code=fetch_result.status_code,
        content_type=fetch_result.content_type,
        content_length=fetch_result.content_length,
        file_name=fetch_result.file_name,
        error=fetch_result.error,
        fetched_at=fetch_result.fetched_at,
    )

    error_type = "PdfTooLarge" if "exceeds size limit" in fetch_result.error else "PdfFetchFailed"
    logger.warning(
        "pdf_processing_failed",
        extra={
            "project_id": str(project_id),
            "source_page_url": source_page_url,
            "source_page_id": str(source_page_id) if source_page_id else None,
            "pdf_url": fetch_result.pdf_url,
            "file_name": fetch_result.file_name,
            "anchor_text": anchor_text,
            "status_code": fetch_result.status_code,
            "content_type": fetch_result.content_type,
            "content_length": fetch_result.content_length,
            "error_type": error_type,
            "error_message": fetch_result.error,
        },
    )


def _log_pdf_detail(
    logger: Logger | LoggerAdapter[Any],
    verbose_pdf_logging: bool,
    event_name: str,
    extra: dict[str, Any],
) -> None:
    if verbose_pdf_logging:
        logger.info(event_name, extra=extra)
        return

    logger.debug(event_name, extra=extra)


def _log_page_pdf_links_found(
    logger: Logger | LoggerAdapter[Any],
    project_id: UUID,
    source_pages_by_url: dict[str, URL],
    h1_by_page_url: dict[str, str | None],
    pdf_links_by_page_url: dict[str, list[DiscoveredPdfLink]],
) -> None:
    grouped_pdf_links: dict[str, list[DiscoveredPdfLink]] = defaultdict(list)

    for page_url, pdf_links in pdf_links_by_page_url.items():
        grouped_pdf_links[page_url].extend(pdf_links)

    for source_page_url, pdf_links in grouped_pdf_links.items():
        if not pdf_links:
            continue

        source_page = source_pages_by_url.get(source_page_url)
        source_page_id = _source_page_id(source_page)

        logger.info(
            "page_pdf_links_found",
            extra={
                "project_id": str(project_id),
                "source_page_url": source_page_url,
                "source_page_id": str(source_page_id) if source_page_id else None,
                "h1": h1_by_page_url.get(source_page_url),
                "pdf_count": len(pdf_links),
                "pdfs": [
                    {
                        "pdf_url": pdf_link.pdf_url,
                        "file_name": derive_pdf_file_name(
                            pdf_url=pdf_link.pdf_url,
                            content_disposition=None,
                        ),
                        "anchor_text": pdf_link.anchor_text,
                    }
                    for pdf_link in pdf_links[:PDF_LOG_PREVIEW_LIMIT]
                ],
            },
        )


def _log_pdf_processing_summary(
    logger: Logger | LoggerAdapter[Any],
    project_id: UUID,
    summary: PdfProcessingSummary,
    max_pdf_documents: int | None,
    max_pdfs_per_page: int | None,
) -> None:
    logger.info(
        "pdf_processing_summary",
        extra={
            "project_id": str(project_id),
            "discovered_pdf_count": summary.discovered_pdf_count,
            "upserted_pdf_count": summary.upserted_pdf_count,
            "processed_pdf_count": summary.processed_pdf_count,
            "parsed_pdf_count": summary.parsed_pdf_count,
            "failed_pdf_count": summary.failed_pdf_count,
            "skipped_pdf_count": summary.skipped_pdf_count,
            "skipped_already_parsed_count": summary.skipped_already_parsed_count,
            "skipped_due_to_limit_count": summary.skipped_due_to_limit_count,
            "max_pdf_documents": max_pdf_documents,
            "max_pdfs_per_page": max_pdfs_per_page,
        },
    )


def _log_sitemap_flow_completed(
    logger: Logger | LoggerAdapter[Any],
    project_id: UUID,
    processed_html_page_count: int,
    summary: PdfProcessingSummary,
) -> None:
    logger.info(
        "sitemap_flow_completed",
        extra={
            "project_id": str(project_id),
            "processed_html_page_count": processed_html_page_count,
            "discovered_pdf_count": summary.discovered_pdf_count,
            "parsed_pdf_count": summary.parsed_pdf_count,
            "failed_pdf_count": summary.failed_pdf_count,
        },
    )


def _source_page_id(
    source_page: URL | None,
) -> UUID | None:
    if source_page is None:
        return None

    return source_page.id
