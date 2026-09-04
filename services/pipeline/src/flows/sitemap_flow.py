from __future__ import annotations

import logging
import sys
from collections import defaultdict
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from logging import Logger, LoggerAdapter
from typing import Any, cast
from urllib.parse import urlparse
from uuid import UUID

from prefect import flow, get_run_logger, tags, task
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from packages.core.crawl_config import ProjectCrawlConfig
from packages.core.crawl_priority import (
    calculate_url_priority,
    is_url_host_allowed,
    normalize_url_for_crawl,
)
from flows.sitemap.pdf_document_service import (
    FailedPdfFetch,
    PdfDocumentService,
    derive_pdf_file_name,
)
from flows.sitemap.pdf_ocr_service import PDF_OCR_EXTRACTOR_VERSION, OcrProcessedPdf, PdfOcrService
from flows.sitemap.pdf_markdown_normalizer import (
    PDF_MARKDOWN_NORMALIZER_VERSION,
    PdfMarkdownNormalizer,
)
from flows.sitemap.service import SitemapService
from flows.sitemap.url_discovery_service import DiscoveredPdfLink, UrlDiscoveryService
from infra.db.session import get_session
from packages.core.db.models.URL import URL
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfDocument import PdfDocument, PdfDocumentStatus
from packages.core.db.repositories.PdfContentSnapshotRepository import PdfContentSnapshotRepository
from packages.core.db.repositories.PdfContentSnapshotPageRepository import (
    PdfContentSnapshotPageRepository,
    PdfSnapshotPageInput,
)
from packages.core.db.repositories.PdfDocumentRepository import (
    PdfDocumentRepository,
)
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLRepository import URLRepository
from packages.core.db.repositories.ProjectUrlScopeRuleRepository import ProjectUrlScopeRuleRepository
from packages.core.db.models.ProjectUrlScopeRule import ProjectUrlScopeRuleType
from packages.core.db.repositories.URLContentSnapshotRepository import URLContentSnapshotRepository
from packages.core.logging import get_logger
from packages.core.logging.formatter import JsonFormatter


DEFAULT_PROCESS_PDFS = True
DEFAULT_PDF_BATCH_SIZE = 5
DEFAULT_OCR_BATCH_SIZE = 1
PDF_MAX_RETRIES = 3
PDF_RETRY_DELAYS_SECONDS = (2, 10, 60)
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
    queued_pdf_count: int = 0
    unchanged_pdf_count: int = 0
    ocr_pending_pdf_count: int = 0
    batch_count: int = 0
    pending_pdf_count: int = 0
    remaining_pdf_count: int = 0
    retry_pdf_count: int = 0
    retry_pending_pdf_count: int = 0
    ocr_batch_count: int = 0
    ocr_processed_pdf_count: int = 0
    ocr_failed_pdf_count: int = 0
    remaining_ocr_count: int = 0
    normalized_pdf_count: int = 0
    normalization_failed_count: int = 0
    pages_normalized_count: int = 0
    selected_pdf_count: int = 0
    newly_parsed_pdf_count: int = 0
    reused_snapshot_pdf_count: int = 0
    llm_ready_pdf_count: int = 0
    download_error_pdf_count: int = 0
    ocr_error_pdf_count: int = 0
    normalization_error_pdf_count: int = 0
    terminal_failed_pdf_count: int = 0
    terminal_failed_pdf_document_ids: set[str] = field(default_factory=set, repr=False)
    document_metrics: list[dict[str, object]] = field(default_factory=list)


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
    pdf_batch_size: int = DEFAULT_PDF_BATCH_SIZE,
    verbose_pdf_logging: bool = False,
    crawl_config_override: dict[str, Any] | None = None,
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

        crawl_config = ProjectCrawlConfig.from_project_with_override(project, crawl_config_override)
        scope_rules = ProjectUrlScopeRuleRepository.find_by_project(session, resolved_project_id)
        excluded_urls = {rule.url for rule in scope_rules if rule.rule_type == ProjectUrlScopeRuleType.EXCLUDE}
        for rule in scope_rules:
            if rule.rule_type == ProjectUrlScopeRuleType.INCLUDE:
                URLRepository.upsert(session, resolved_project_id, rule.url, force_pending=True)
        resolved_sitemap_url = sitemap_url if sitemap_url is not None else (crawl_config_override or {}).get("sitemap_url", project.sitemap_url)
        resolved_seed_url = seed_url or (crawl_config_override or {}).get("website_url") or project.website_url or project.base_url
        resolved_max_urls = max_discovered_urls or crawl_config.max_urls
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
                "pdf_discovery_deferred": True,
                "request_timeout": crawl_config.request_timeout,
                "retry_count": crawl_config.retry_count,
                "concurrency_limit": crawl_config.concurrency_limit,
                "respect_robots_txt": crawl_config.respect_robots_txt,
                "verbose_pdf_logging": verbose_pdf_logging,
            },
        )
        if process_pdfs:
            flow_logger.warning(
                "sitemap_pdf_processing_deferred",
                extra={
                    "project_id": str(resolved_project_id),
                    "reason": "PDF discovery and processing run after HTML crawl",
                },
            )

        sitemap_entries = _fetch_sitemap_entries(
            sitemap_url=resolved_sitemap_url,
            crawl_config=crawl_config,
        )

        if sitemap_entries:
            flow_logger.info("Fetched %d URLs from sitemap", len(sitemap_entries))

            filtered_sitemap_entries = _filter_sitemap_entries(
                sitemap_entries=sitemap_entries,
                crawl_config=crawl_config,
            )
            filtered_sitemap_entries = [entry for entry in filtered_sitemap_entries if str(entry["url"]) not in excluded_urls]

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
                URLRepository.upsert(
                    session=session,
                    project_id=resolved_project_id,
                    url=str(entry["url"]),
                    lastmod=_parse_lastmod(entry.get("lastmod")),
                )

            flow_logger.info("Upserted %d sitemap URLs", len(limited_sitemap_entries))
            _log_sitemap_flow_completed(
                logger=flow_logger,
                project_id=resolved_project_id,
                processed_html_page_count=len(limited_sitemap_entries),
            )
            return {"discovered_url_count": len(limited_sitemap_entries)}

        flow_logger.info(
            "No sitemap configured/found. Falling back to internal link discovery.",
        )

        discovery_service = UrlDiscoveryService(scope_config=crawl_config)
        discovered_pages = discovery_service.discover_without_sitemap(
            seed_url=resolved_seed_url,
            max_urls=resolved_max_urls,
            max_depth=crawl_config.max_depth,
            timeout_seconds=crawl_config.request_timeout,
            retry_count=crawl_config.retry_count,
            respect_robots_txt=crawl_config.respect_robots_txt,
            discover_pdf_links=False,
            project_id=str(resolved_project_id),
        )

        flow_logger.info("Discovered %d URLs without sitemap", len(discovered_pages))

        for page in discovered_pages[:20]:
            flow_logger.debug(
                "internal_discovery_url_discovered",
                extra={"project_id": str(resolved_project_id), "page_url": page.url},
            )

        for page in discovered_pages:
            if page.url in excluded_urls:
                continue
            URLRepository.upsert(
                session=session,
                project_id=resolved_project_id,
                url=page.url,
                lastmod=_parse_lastmod(page.lastmod),
                force_pending=True,
            )
        flow_logger.info("Upserted %d discovered URLs", len(discovered_pages))
        _log_sitemap_flow_completed(
            logger=flow_logger,
            project_id=resolved_project_id,
            processed_html_page_count=len(discovered_pages),
        )
        return {"discovered_url_count": len(discovered_pages)}


@flow(name="pdf-processing-flow")
def pdf_processing_flow(
    project_id: UUID,
    seed_url: str | None = None,
    max_pdf_documents: int | None = None,
    max_pdfs_per_page: int | None = None,
    pdf_batch_size: int = DEFAULT_PDF_BATCH_SIZE,
    ocr_batch_size: int = DEFAULT_OCR_BATCH_SIZE,
    verbose_pdf_logging: bool = False,
    crawl_config_override: dict[str, Any] | None = None,
    url_ids: list[UUID] | None = None,
) -> dict[str, object]:
    _ensure_application_logging_configured(verbose_pdf_logging=verbose_pdf_logging)
    flow_logger = _get_flow_logger()
    flow_logger.info(
        "pdf_processing_flow_started",
        extra={
            "project_id": str(project_id),
            "seed_url": seed_url,
            "pdf_batch_size": pdf_batch_size,
            "ocr_batch_size": ocr_batch_size,
            "verbose_pdf_logging": verbose_pdf_logging,
        },
    )
    if pdf_batch_size <= 0:
        raise ValueError("pdf_batch_size must be greater than zero")
    if ocr_batch_size <= 0:
        raise ValueError("ocr_batch_size must be greater than zero")

    project_tag = f"project:{project_id}"
    with tags(project_tag):
        discovery = _submit_pdf_task(
            discover_pdf_documents_task,
            project_id=project_id,
            max_pdf_documents=max_pdf_documents,
            max_pdfs_per_page=max_pdfs_per_page,
            crawl_config_override=crawl_config_override,
            url_ids=url_ids,
        ).result()

    summary = PdfProcessingSummary(
        discovered_pdf_count=int(discovery["discovered_pdf_count"]),
        upserted_pdf_count=int(discovery["upserted_pdf_count"]),
        skipped_due_to_limit_count=int(discovery["skipped_due_to_limit_count"]),
        pending_pdf_count=int(discovery["pending_pdf_count"]),
    )
    resolved_max_pdfs = int(discovery["max_pdf_documents"])
    resolved_max_pdfs_per_page = int(discovery["max_pdfs_per_page"])
    request_timeout = int(discovery["request_timeout"])
    retry_count = int(discovery["retry_count"])
    allowed_hosts = tuple(str(host) for host in discovery["allowed_hosts"])

    remaining_budget = resolved_max_pdfs
    while remaining_budget > 0:
        claim_size = min(pdf_batch_size, remaining_budget)
        with tags(project_tag):
            claimed_documents = _submit_pdf_task(
                claim_pdf_documents_task,
                project_id=project_id,
                batch_size=claim_size,
            ).result()
        if not claimed_documents:
            break

        summary.batch_count += 1
        summary.queued_pdf_count += len(claimed_documents)
        summary.processed_pdf_count += len(claimed_documents)
        summary.selected_pdf_count += len(claimed_documents)
        remaining_budget -= len(claimed_documents)
        document_metrics = {
            str(document["pdf_document_id"]): _new_document_metric(document)
            for document in claimed_documents
        }

        with tags(project_tag):
            parse_futures = [
                _submit_pdf_task(
                    parse_pdf_document_task,
                    project_id=project_id,
                    pdf_document_id=UUID(str(document["pdf_document_id"])),
                    request_timeout=request_timeout,
                    retry_count=retry_count,
                    allowed_hosts=allowed_hosts,
                )
                for document in claimed_documents
            ]
        parse_results = [future.result() for future in parse_futures]

        normalize_inputs: list[dict[str, object]] = []
        ocr_inputs: list[dict[str, object]] = []
        for result in parse_results:
            metric = document_metrics[str(result["pdf_document_id"])]
            metric["tasks"]["parse"] = _task_metric(result)
            _apply_parse_result(summary, metric, result)
            if result["status"] == "parsed":
                if result["needs_ocr"]:
                    ocr_inputs.append(result)
                else:
                    normalize_inputs.append(result)

        for ocr_chunk in _chunks(ocr_inputs, ocr_batch_size):
            with tags(project_tag):
                ocr_futures = [
                    _submit_pdf_task(
                        ocr_pdf_document_task,
                        project_id=project_id,
                        pdf_document_id=UUID(str(result["pdf_document_id"])),
                        native_snapshot_id=UUID(str(result["snapshot_id"])),
                        retry_count=retry_count,
                    )
                    for result in ocr_chunk
                ]
            for result in (future.result() for future in ocr_futures):
                metric = document_metrics[str(result["pdf_document_id"])]
                metric["tasks"]["ocr"] = _task_metric(result)
                _apply_ocr_result(summary, metric, result)
                if result["status"] == "ocr_completed":
                    normalize_inputs.append(result)

        with tags(project_tag):
            normalize_futures = [
                _submit_pdf_task(
                    normalize_pdf_document_task,
                    project_id=project_id,
                    pdf_document_id=UUID(str(result["pdf_document_id"])),
                    source_snapshot_id=UUID(str(result["snapshot_id"])),
                )
                for result in normalize_inputs
            ]
        for result in (future.result() for future in normalize_futures):
            metric = document_metrics[str(result["pdf_document_id"])]
            metric["tasks"]["normalize"] = _task_metric(result)
            _apply_normalize_result(summary, metric, result)

        summary.document_metrics.extend(document_metrics.values())

    with tags(project_tag):
        counts = _submit_pdf_task(pdf_processing_counts_task, project_id=project_id).result()
    summary.remaining_pdf_count = int(counts["remaining_pdf_count"])
    summary.remaining_ocr_count = int(counts["remaining_ocr_count"])
    summary.skipped_due_to_limit_count += summary.remaining_pdf_count
    _log_pdf_processing_summary(
        logger=flow_logger,
        project_id=project_id,
        summary=summary,
        max_pdf_documents=resolved_max_pdfs,
        max_pdfs_per_page=resolved_max_pdfs_per_page,
        pdf_batch_size=pdf_batch_size,
    )
    metrics: dict[str, object] = cast(
        dict[str, object], _summary_to_metrics(discovered_url_count=0, summary=summary)
    )
    metrics["document_metrics"] = summary.document_metrics
    flow_logger.info("pdf_processing_flow_completed", extra={"project_id": str(project_id), **metrics})
    return metrics


@task(name="discover-project-pdf-documents")
def discover_pdf_documents_task(
    project_id: UUID,
    max_pdf_documents: int | None,
    max_pdfs_per_page: int | None,
    crawl_config_override: dict[str, Any] | None = None,
    url_ids: list[UUID] | None = None,
) -> dict[str, object]:
    """Discover and persist PDF links without holding a DB transaction during HEAD requests."""
    with get_session() as session:
        project = ProjectRepository.find_by_id(session=session, entity_id=project_id)
        if project is None:
            raise ValueError(f"Project not found: {project_id}")
        crawl_config = ProjectCrawlConfig.from_project_with_override(project, crawl_config_override)
        source_pages = URLRepository.find_by_project(session=session, project_id=project_id)
        if url_ids is not None:
            requested_ids = set(url_ids)
            source_pages = [page for page in source_pages if page.id in requested_ids]
        snapshots = URLContentSnapshotRepository.find_latest_by_url_ids(
            session=session,
            url_ids=[source_page.id for source_page in source_pages],
        )
        discovery_inputs: list[tuple[UUID, str, str]] = []
        for source_page in source_pages:
            snapshot = snapshots.get(source_page.id)
            if snapshot is not None and snapshot.raw_html:
                discovery_inputs.append((source_page.id, source_page.url, snapshot.raw_html))
        resolved_max_pdfs = crawl_config.max_pdfs if max_pdf_documents is None else max_pdf_documents
        # ``max_pdf_documents`` is an optional one-off processing budget. The persistent
        # project library is always bounded by the project's configured PDF limit.
        project_pdf_limit = crawl_config.max_pdfs
        resolved_max_pdfs_per_page = (
            crawl_config.max_pdfs_per_page if max_pdfs_per_page is None else max_pdfs_per_page
        )
        active_pdf_urls = set(
            session.scalars(
                select(PdfDocument.pdf_url)
                .where(PdfDocument.project_id == project_id)
                .where(PdfDocument.is_within_project_limit.is_(True))
            ).all()
        )
        known_pdf_urls = set(
            session.scalars(
                select(PdfDocument.pdf_url).where(PdfDocument.project_id == project_id)
            ).all()
        )

    discovery_service = UrlDiscoveryService(scope_config=crawl_config)
    checked_pdf_urls: set[str] = set()
    checked_pdf_url_results: dict[str, bool] = {}
    discovered_pdf_urls: set[str] = set()
    pdf_links: list[DiscoveredPdfLink] = []
    source_page_ids_by_url = {url: source_page_id for source_page_id, url, _ in discovery_inputs}
    for _, source_page_url, raw_html in discovery_inputs:
        remaining_pdf_slots = max(
            project_pdf_limit - len(active_pdf_urls) - len(discovered_pdf_urls),
            0,
        )
        if remaining_pdf_slots == 0:
            break
        links = discovery_service.discover_pdf_links_from_html(
            source_page_url=source_page_url,
            html=raw_html,
            timeout_seconds=min(crawl_config.request_timeout, 5),
            checked_pdf_urls=checked_pdf_urls,
            checked_pdf_url_results=checked_pdf_url_results,
            max_links=min(resolved_max_pdfs_per_page, remaining_pdf_slots),
        )
        pdf_links.extend(links)
        discovered_pdf_urls.update(link.pdf_url for link in links if link.pdf_url not in known_pdf_urls)

    accepted_links, skipped_for_page_limit = _filter_pdf_links(
        pdf_links=pdf_links,
        crawl_config=crawl_config,
        max_pdfs_per_page=resolved_max_pdfs_per_page,
    )
    selected_links: list[DiscoveredPdfLink] = []
    selected_pdf_urls = set(active_pdf_urls)
    remaining_pdf_slots = max(project_pdf_limit - len(active_pdf_urls), 0)
    for pdf_link in accepted_links:
        if pdf_link.pdf_url in selected_pdf_urls:
            selected_links.append(pdf_link)
            continue
        # Raising the project limit discovers new documents only. Previously excluded
        # history stays excluded rather than silently changing the project's PDF set.
        if pdf_link.pdf_url in known_pdf_urls:
            continue
        if remaining_pdf_slots <= 0:
            continue
        selected_pdf_urls.add(pdf_link.pdf_url)
        remaining_pdf_slots -= 1
        selected_links.append(pdf_link)

    skipped_for_project_limit = max(len(accepted_links) - len(selected_links), 0)
    with get_session() as session:
        upserted_count = 0
        for pdf_link in selected_links:
            source_page_id = source_page_ids_by_url.get(pdf_link.source_page_url)
            if source_page_id is None:
                continue
            PdfDocumentRepository.upsert_discovered(
                session=session,
                project_id=project_id,
                source_page_id=source_page_id,
                pdf_url=pdf_link.pdf_url,
                anchor_text=pdf_link.anchor_text,
                is_within_project_limit=True,
            )
            upserted_count += 1
        pending_count = _pending_pdf_count(session, project_id)

    return {
        "discovered_pdf_count": len({link.pdf_url for link in selected_links}),
        "upserted_pdf_count": upserted_count,
        "skipped_due_to_limit_count": skipped_for_page_limit + skipped_for_project_limit,
        "pending_pdf_count": pending_count,
        "max_pdf_documents": resolved_max_pdfs,
        "max_pdfs_per_page": resolved_max_pdfs_per_page,
        "request_timeout": crawl_config.request_timeout,
        "retry_count": crawl_config.retry_count,
        "allowed_hosts": list(crawl_config.allowed_hosts),
        **_prefect_provenance(),
    }


@task(name="claim-pdf-document-batch")
def claim_pdf_documents_task(project_id: UUID, batch_size: int) -> list[dict[str, object]]:
    """Claim one bounded batch and commit before document work begins."""
    with get_session() as session:
        documents = PdfDocumentRepository.claim_next_pending_batch(
            session=session,
            project_id=project_id,
            batch_size=batch_size,
        )
        claimed = [
            {
                "pdf_document_id": str(document.id),
                "pdf_url": document.pdf_url,
                "retry_count": document.retry_count,
            }
            for document in documents
        ]
    provenance = _prefect_provenance()
    return [{**document, **provenance} for document in claimed]


@task(name="download-and-parse-pdf-document")
def parse_pdf_document_task(
    project_id: UUID,
    pdf_document_id: UUID,
    request_timeout: int,
    retry_count: int,
    allowed_hosts: tuple[str, ...],
) -> dict[str, object]:
    """Download and parse one claimed PDF; DB writes occur only before and after I/O."""
    with get_session() as session:
        document = PdfDocumentRepository.find_by_id(session=session, entity_id=pdf_document_id)
        if document is None or document.project_id != project_id:
            raise ValueError(f"PDF document not found for project: {pdf_document_id}")
        pdf_url = document.pdf_url

    try:
        fetch_result = PdfDocumentService(
            timeout_seconds=request_timeout,
            retry_count=0,
            allowed_hosts=allowed_hosts,
        ).fetch_and_parse(pdf_url)
    except Exception as exc:
        fetch_result = _unexpected_pdf_failure(pdf_url, exc)

    with get_session() as session:
        document = PdfDocumentRepository.find_by_id(session=session, entity_id=pdf_document_id)
        if document is None:
            raise ValueError(f"PDF document disappeared while processing: {pdf_document_id}")
        if isinstance(fetch_result, FailedPdfFetch):
            retry_scheduled = _schedule_download_retry(
                pdf_document=document,
                result=fetch_result,
                max_retry_count=max(0, min(retry_count, PDF_MAX_RETRIES)),
            )
            if not retry_scheduled:
                PdfDocumentRepository.mark_failed(
                    document,
                    error=fetch_result.error,
                    checked_at=fetch_result.fetched_at,
                )
            return {
                "pdf_document_id": str(pdf_document_id),
                "pdf_url": pdf_url,
                "status": "retry_pending" if retry_scheduled else "failed",
                "error": fetch_result.error,
                "retry_count": document.retry_count,
                **_prefect_provenance(),
            }

        snapshot, created = PdfContentSnapshotRepository.create_if_changed(
            session=session,
            pdf_document_id=document.id,
            content_hash=fetch_result.content_hash,
            markdown_content=fetch_result.markdown_content,
            text_content=fetch_result.text_content,
            title=fetch_result.title,
            file_name=fetch_result.file_name,
            pdf_type=fetch_result.pdf_type,
            page_count=fetch_result.page_count,
            confidence=fetch_result.confidence,
            pages_needing_ocr=fetch_result.pages_needing_ocr,
            pages_ocr_processed=[],
            pages_with_tables=fetch_result.pages_with_tables,
            pages_with_columns=fetch_result.pages_with_columns,
            is_complex_layout=fetch_result.is_complex_layout,
            has_encoding_issues=fetch_result.has_encoding_issues,
            final_url=fetch_result.final_url,
            status_code=fetch_result.status_code,
            content_type=fetch_result.content_type,
            content_length=fetch_result.content_length,
            fetched_at=fetch_result.fetched_at,
            extractor_version="pdf-inspector-native-v1",
        )
        _save_native_snapshot_pages(session, snapshot.id, fetch_result)
        PdfDocumentRepository.mark_parsed(
            document,
            bool(fetch_result.pages_needing_ocr),
            fetch_result.fetched_at,
        )
        return {
            "pdf_document_id": str(pdf_document_id),
            "pdf_url": pdf_url,
            "status": "parsed",
            "snapshot_id": str(snapshot.id),
            "created": created,
            "needs_ocr": bool(fetch_result.pages_needing_ocr),
            "retry_count": document.retry_count,
            **_prefect_provenance(),
        }


@task(name="ocr-pdf-document")
def ocr_pdf_document_task(
    project_id: UUID,
    pdf_document_id: UUID,
    native_snapshot_id: UUID,
    retry_count: int,
) -> dict[str, object]:
    """OCR one document after its native snapshot has been committed."""
    with get_session() as session:
        document = PdfDocumentRepository.find_by_id(session=session, entity_id=pdf_document_id)
        snapshot = session.get(PdfContentSnapshot, native_snapshot_id)
        if document is None or document.project_id != project_id or snapshot is None:
            raise ValueError(f"PDF OCR input was not found: {pdf_document_id}")
        pdf_url = document.pdf_url
        content_hash = snapshot.content_hash
        if not content_hash:
            PdfDocumentRepository.mark_failed(
                document,
                error="No native PDF snapshot is available for OCR.",
                checked_at=datetime.now(timezone.utc),
            )
            return {
                "pdf_document_id": str(pdf_document_id),
                "pdf_url": pdf_url,
                "status": "failed",
                "error": "No native PDF snapshot is available for OCR.",
                "retry_count": document.retry_count,
                **_prefect_provenance(),
            }

    try:
        result = PdfOcrService().process(pdf_url, content_hash)
    except Exception as exc:
        result = _unexpected_pdf_failure(pdf_url, exc)

    with get_session() as session:
        document = PdfDocumentRepository.find_by_id(session=session, entity_id=pdf_document_id)
        native_snapshot = session.get(PdfContentSnapshot, native_snapshot_id)
        if document is None or native_snapshot is None:
            raise ValueError(f"PDF OCR input disappeared: {pdf_document_id}")
        if isinstance(result, FailedPdfFetch):
            retry_scheduled = _schedule_ocr_retry(
                pdf_document=document,
                result=result,
                max_retry_count=max(0, min(retry_count, PDF_MAX_RETRIES)),
            )
            if not retry_scheduled:
                PdfDocumentRepository.mark_failed(document, error=result.error, checked_at=result.fetched_at)
            return {
                "pdf_document_id": str(pdf_document_id),
                "pdf_url": document.pdf_url,
                "status": "retry_pending" if retry_scheduled else "failed",
                "error": result.error,
                "retry_count": document.retry_count,
                **_prefect_provenance(),
            }

        ocr_snapshot = _save_ocr_snapshot(
            session=session,
            pdf_document=document,
            native_snapshot=native_snapshot,
            result=result,
        )
        PdfDocumentRepository.mark_ocr_completed(document, checked_at=datetime.now(timezone.utc))
        return {
            "pdf_document_id": str(pdf_document_id),
            "pdf_url": document.pdf_url,
            "status": "ocr_completed",
            "snapshot_id": str(ocr_snapshot.id),
            "retry_count": document.retry_count,
            **_prefect_provenance(),
        }


@task(name="normalize-pdf-document")
def normalize_pdf_document_task(
    project_id: UUID,
    pdf_document_id: UUID,
    source_snapshot_id: UUID,
) -> dict[str, object]:
    """Normalize a committed snapshot without retaining DB state during CPU work."""
    with get_session() as session:
        document = PdfDocumentRepository.find_by_id(session=session, entity_id=pdf_document_id)
        source_snapshot = session.get(PdfContentSnapshot, source_snapshot_id)
        if document is None or document.project_id != project_id or source_snapshot is None:
            raise ValueError(f"PDF normalization input was not found: {pdf_document_id}")
        pages = PdfContentSnapshotPageRepository.find_by_snapshot_id(session, source_snapshot.id)
        snapshot_payload = _snapshot_normalization_payload(source_snapshot, pages)
        pdf_url = document.pdf_url
        retry_count = document.retry_count

    if not snapshot_payload["content_hash"] or snapshot_payload["pages_needing_ocr"] or not snapshot_payload["pages"]:
        return {
            "pdf_document_id": str(pdf_document_id),
            "pdf_url": pdf_url,
            "status": "normalization_skipped",
            "retry_count": retry_count,
            **_prefect_provenance(),
        }
    try:
        normalized = PdfMarkdownNormalizer().normalize(snapshot_payload["pages"])
    except Exception as exc:
        logger.exception("pdf_markdown_normalization_failed", extra={"snapshot_id": str(source_snapshot_id)})
        return {
            "pdf_document_id": str(pdf_document_id),
            "pdf_url": pdf_url,
            "status": "normalization_failed",
            "error": str(exc),
            "retry_count": retry_count,
            **_prefect_provenance(),
        }

    with get_session() as session:
        source_snapshot = session.get(PdfContentSnapshot, source_snapshot_id)
        if source_snapshot is None:
            raise ValueError(f"PDF source snapshot disappeared: {source_snapshot_id}")
        if source_snapshot.content_hash is None:
            raise ValueError(f"PDF source snapshot has no content hash: {source_snapshot_id}")
        snapshot, created = PdfContentSnapshotRepository.create_if_changed(
            session=session,
            pdf_document_id=source_snapshot.pdf_document_id,
            content_hash=source_snapshot.content_hash,
            markdown_content=normalized.markdown_content,
            text_content=normalized.text_content,
            title=source_snapshot.title,
            file_name=source_snapshot.file_name,
            pdf_type=source_snapshot.pdf_type,
            page_count=source_snapshot.page_count,
            confidence=source_snapshot.confidence,
            pages_needing_ocr=[],
            pages_ocr_processed=source_snapshot.pages_ocr_processed,
            pages_with_tables=source_snapshot.pages_with_tables,
            pages_with_columns=source_snapshot.pages_with_columns,
            is_complex_layout=source_snapshot.is_complex_layout,
            has_encoding_issues=source_snapshot.has_encoding_issues,
            final_url=source_snapshot.final_url or "",
            status_code=source_snapshot.status_code,
            content_type=source_snapshot.content_type,
            content_length=source_snapshot.content_length or 0,
            fetched_at=datetime.now(timezone.utc),
            extractor_version=f"{source_snapshot.extractor_version}+{PDF_MARKDOWN_NORMALIZER_VERSION}",
        )
        if created:
            PdfContentSnapshotPageRepository.create_many_if_empty(session, snapshot.id, normalized.pages)
        return {
            "pdf_document_id": str(pdf_document_id),
            "pdf_url": pdf_url,
            "status": "normalized" if created else "unchanged",
            "snapshot_id": str(snapshot.id),
            "page_count": len(normalized.pages),
            "retry_count": retry_count,
            **_prefect_provenance(),
        }


@task(name="collect-pdf-processing-counts")
def pdf_processing_counts_task(project_id: UUID) -> dict[str, object]:
    with get_session() as session:
        return {
            "remaining_pdf_count": _claimable_pending_pdf_count(session, project_id),
            "remaining_ocr_count": _claimable_ocr_pending_count(session, project_id),
            "retry_pending_pdf_count": _scheduled_retry_count(session, project_id),
            **_prefect_provenance(),
        }


def _discover_pdf_links_from_snapshots(
    session: Session,
    source_pages: list[URL],
    crawl_config: ProjectCrawlConfig,
) -> dict[str, list[DiscoveredPdfLink]]:
    snapshots = URLContentSnapshotRepository.find_latest_by_url_ids(
        session=session,
        url_ids=[source_page.id for source_page in source_pages],
    )
    discovery_service = UrlDiscoveryService(scope_config=crawl_config)
    links_by_page_url: dict[str, list[DiscoveredPdfLink]] = {}
    checked_pdf_urls: set[str] = set()
    checked_pdf_url_results: dict[str, bool] = {}
    discovered_pdf_urls: set[str] = set()
    for source_page in source_pages:
        remaining_pdf_slots = max(crawl_config.max_pdfs - len(discovered_pdf_urls), 0)
        if remaining_pdf_slots == 0:
            break
        snapshot = snapshots.get(source_page.id)
        if snapshot is None or not snapshot.raw_html:
            continue
        pdf_links = discovery_service.discover_pdf_links_from_html(
            source_page_url=source_page.url,
            html=snapshot.raw_html,
            timeout_seconds=min(crawl_config.request_timeout, 5),
            checked_pdf_urls=checked_pdf_urls,
            checked_pdf_url_results=checked_pdf_url_results,
            max_links=min(crawl_config.max_pdfs_per_page, remaining_pdf_slots),
        )
        links_by_page_url[source_page.url] = pdf_links
        discovered_pdf_urls.update(link.pdf_url for link in pdf_links)
    return links_by_page_url


def _filter_pdf_links(
    *,
    pdf_links: list[DiscoveredPdfLink],
    crawl_config: ProjectCrawlConfig,
    max_pdfs_per_page: int | None,
) -> tuple[list[DiscoveredPdfLink], int]:
    ordered_links = sorted(
        pdf_links,
        key=lambda link: (link.source_priority, link.discovery_depth, link.source_page_url),
    )
    accepted_links: list[DiscoveredPdfLink] = []
    accepted_count_by_page: dict[str, int] = {}
    skipped_for_page_limit = 0
    for pdf_link in ordered_links:
        normalized_pdf_url = normalize_url_for_crawl(pdf_link.pdf_url, preserve_query=True)
        if normalized_pdf_url is None or not is_url_host_allowed(normalized_pdf_url, crawl_config):
            continue
        page_count = accepted_count_by_page.get(pdf_link.source_page_url, 0)
        if max_pdfs_per_page is not None and page_count >= max_pdfs_per_page:
            skipped_for_page_limit += 1
            continue
        accepted_count_by_page[pdf_link.source_page_url] = page_count + 1
        accepted_links.append(replace(pdf_link, pdf_url=normalized_pdf_url))
    return accepted_links, skipped_for_page_limit


def _submit_pdf_task(prefect_task: Any, **kwargs: Any) -> Any:
    """Submit inside a flow, while allowing focused tests to call ``flow.fn``."""
    try:
        return prefect_task.submit(**kwargs)
    except RuntimeError:
        return _ImmediateTaskResult(prefect_task.fn(**kwargs))


@dataclass(frozen=True)
class _ImmediateTaskResult:
    value: Any

    def result(self) -> Any:
        return self.value


def _prefect_provenance() -> dict[str, str | None]:
    try:
        from prefect.runtime import flow_run, task_run

        return {
            "prefect_flow_run_id": str(flow_run.id) if flow_run.id else None,
            "prefect_task_run_id": str(task_run.id) if task_run.id else None,
        }
    except Exception:
        return {"prefect_flow_run_id": None, "prefect_task_run_id": None}


def _unexpected_pdf_failure(pdf_url: str, exc: Exception) -> FailedPdfFetch:
    return FailedPdfFetch(
        pdf_url=pdf_url,
        status_code=None,
        content_type=None,
        content_length=None,
        file_name=None,
        error=f"Unexpected PDF processing error: {exc}",
        fetched_at=datetime.now(timezone.utc),
    )


def _snapshot_normalization_payload(
    source_snapshot: Any,
    pages: list[Any],
) -> dict[str, Any]:
    return {
        "content_hash": source_snapshot.content_hash,
        "pages_needing_ocr": list(source_snapshot.pages_needing_ocr or []),
        "pages": [
            PdfSnapshotPageInput(
                page_number=page.page_number,
                source=page.source,
                raw_markdown=page.raw_markdown,
                normalized_markdown=page.normalized_markdown,
                text_content=page.text_content,
                ocr_confidence=page.ocr_confidence,
                has_table=page.has_table,
                has_columns=page.has_columns,
                normalization_warnings=page.normalization_warnings,
            )
            for page in pages
        ],
    }


def _new_document_metric(document: dict[str, object]) -> dict[str, Any]:
    return {
        "pdf_document_id": document["pdf_document_id"],
        "pdf_url": document["pdf_url"],
        "status": "claimed",
        "retry_count": document["retry_count"],
        "snapshot_outcome": None,
        "llm_ready": False,
        "retry_pending": False,
        "error_category": None,
        "prefect_flow_run_id": document.get("prefect_flow_run_id"),
        "tasks": {"claim": _task_metric(document)},
    }


def _task_metric(result: dict[str, object]) -> dict[str, object]:
    return {
        key: result[key]
        for key in (
            "status",
            "prefect_task_run_id",
            "prefect_flow_run_id",
            "retry_count",
            "error",
        )
        if key in result
    }


def _apply_parse_result(
    summary: PdfProcessingSummary,
    metric: dict[str, Any],
    result: dict[str, object],
) -> None:
    metric["status"] = result["status"]
    metric["retry_count"] = result["retry_count"]
    if result["status"] == "parsed":
        created = bool(result["created"])
        metric["snapshot_outcome"] = "new" if created else "reused"
        summary.parsed_pdf_count += int(created)
        summary.newly_parsed_pdf_count += int(created)
        summary.unchanged_pdf_count += int(not created)
        summary.reused_snapshot_pdf_count += int(not created)
        summary.ocr_pending_pdf_count += int(bool(result["needs_ocr"]))
    elif result["status"] == "retry_pending":
        _record_retry_pending(summary, metric)
    else:
        summary.failed_pdf_count += 1
        summary.download_error_pdf_count += 1
        _record_terminal_failure(summary, metric, category="download")
        metric["error"] = result.get("error")


def _apply_ocr_result(
    summary: PdfProcessingSummary,
    metric: dict[str, Any],
    result: dict[str, object],
) -> None:
    summary.ocr_processed_pdf_count += 1
    metric["status"] = result["status"]
    metric["retry_count"] = result["retry_count"]
    if result["status"] == "retry_pending":
        _record_retry_pending(summary, metric)
    elif result["status"] == "failed":
        summary.ocr_failed_pdf_count += 1
        summary.ocr_error_pdf_count += 1
        _record_terminal_failure(summary, metric, category="ocr")
        metric["error"] = result.get("error")


def _apply_normalize_result(
    summary: PdfProcessingSummary,
    metric: dict[str, Any],
    result: dict[str, object],
) -> None:
    metric["status"] = result["status"]
    metric["retry_count"] = result["retry_count"]
    if result["status"] == "normalized":
        summary.normalized_pdf_count += 1
        summary.pages_normalized_count += cast(int, result["page_count"])
        summary.llm_ready_pdf_count += 1
        metric["llm_ready"] = True
    elif result["status"] == "unchanged":
        summary.llm_ready_pdf_count += 1
        metric["llm_ready"] = True
    elif result["status"] == "normalization_failed":
        summary.normalization_failed_count += 1
        summary.normalization_error_pdf_count += 1
        _record_terminal_failure(summary, metric, category="normalization")
        metric["error"] = result.get("error")


def _record_retry_pending(summary: PdfProcessingSummary, metric: dict[str, Any]) -> None:
    summary.retry_pdf_count += 1
    summary.retry_pending_pdf_count += 1
    metric["retry_pending"] = True


def _record_terminal_failure(
    summary: PdfProcessingSummary,
    metric: dict[str, Any],
    *,
    category: str,
) -> None:
    metric["error_category"] = category
    pdf_document_id = str(metric["pdf_document_id"])
    _record_terminal_failure_for_document(summary, pdf_document_id)


def _record_terminal_failure_for_document(
    summary: PdfProcessingSummary,
    pdf_document_id: str,
) -> None:
    if pdf_document_id not in summary.terminal_failed_pdf_document_ids:
        summary.terminal_failed_pdf_document_ids.add(pdf_document_id)
        summary.terminal_failed_pdf_count += 1


def _chunks(values: list[dict[str, object]], size: int) -> list[list[dict[str, object]]]:
    return [values[index : index + size] for index in range(0, len(values), size)]


def _summary_to_metrics(
    discovered_url_count: int,
    summary: PdfProcessingSummary,
) -> dict[str, int]:
    return {
        "discovered_url_count": discovered_url_count,
        "discovered_pdf_count": summary.discovered_pdf_count,
        "processed_pdf_count": summary.processed_pdf_count,
        "selected_pdf_count": summary.selected_pdf_count,
        "parsed_pdf_count": summary.parsed_pdf_count,
        "newly_parsed_pdf_count": summary.newly_parsed_pdf_count,
        "failed_pdf_count": summary.failed_pdf_count,
        "skipped_pdf_count": summary.skipped_pdf_count,
        "queued_pdf_count": summary.queued_pdf_count,
        "unchanged_pdf_count": summary.unchanged_pdf_count,
        "reused_snapshot_pdf_count": summary.reused_snapshot_pdf_count,
        "llm_ready_pdf_count": summary.llm_ready_pdf_count,
        "ocr_pending_pdf_count": summary.ocr_pending_pdf_count,
        "pdf_batch_count": summary.batch_count,
        "pending_pdf_count": summary.pending_pdf_count,
        "remaining_pdf_count": summary.remaining_pdf_count,
        "retry_pdf_count": summary.retry_pdf_count,
        "retry_pending_pdf_count": summary.retry_pending_pdf_count,
        "ocr_batch_count": summary.ocr_batch_count,
        "ocr_processed_pdf_count": summary.ocr_processed_pdf_count,
        "ocr_failed_pdf_count": summary.ocr_failed_pdf_count,
        "download_error_pdf_count": summary.download_error_pdf_count,
        "ocr_error_pdf_count": summary.ocr_error_pdf_count,
        "remaining_ocr_count": summary.remaining_ocr_count,
        "normalized_pdf_count": summary.normalized_pdf_count,
        "normalization_failed_count": summary.normalization_failed_count,
        "normalization_error_pdf_count": summary.normalization_error_pdf_count,
        "terminal_failed_pdf_count": summary.terminal_failed_pdf_count,
        "pages_normalized_count": summary.pages_normalized_count,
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
    pdf_batch_size: int = DEFAULT_PDF_BATCH_SIZE,
    verbose_pdf_logging: bool = False,
    ocr_batch_size: int = DEFAULT_OCR_BATCH_SIZE,
) -> PdfProcessingSummary:
    if crawl_config is None:
        first_host = urlparse(pdf_links[0].source_page_url).hostname if pdf_links else "localhost"
        crawl_config = ProjectCrawlConfig(
            allowed_hosts=(first_host or "localhost",),
            respect_robots_txt=False,
        )
    accepted_links, skipped_for_page_limit = _filter_pdf_links(
        pdf_links=pdf_links,
        crawl_config=crawl_config,
        max_pdfs_per_page=max_pdfs_per_page,
    )

    unique_pdf_urls = {pdf_link.pdf_url for pdf_link in accepted_links}
    summary = PdfProcessingSummary(discovered_pdf_count=len(unique_pdf_urls))
    summary.skipped_due_to_limit_count = skipped_for_page_limit

    for pdf_link in accepted_links:
        source_page = source_pages_by_url.get(pdf_link.source_page_url)
        if source_page is None:
            source_page = URLRepository.find_by_project_and_url(
                session=session,
                project_id=project_id,
                url=pdf_link.source_page_url,
            )
        if source_page is None:
            continue
        PdfDocumentRepository.upsert_discovered(
            session=session,
            project_id=project_id,
            source_page_id=source_page.id,
            pdf_url=pdf_link.pdf_url,
            anchor_text=pdf_link.anchor_text,
        )
        summary.upserted_pdf_count += 1

    summary.pending_pdf_count = _pending_pdf_count(session, project_id)
    if not process_pdfs:
        summary.skipped_pdf_count = summary.pending_pdf_count
        return summary

    logger.info(
        "pdf_processing_started",
        extra={
            "project_id": str(project_id),
            "discovered_pdf_count": summary.discovered_pdf_count,
            "pending_pdf_count": summary.pending_pdf_count,
            "max_pdf_documents": max_pdf_documents,
            "max_pdfs_per_page": max_pdfs_per_page,
            "pdf_batch_size": pdf_batch_size,
        },
    )
    pdf_service = PdfDocumentService(
        timeout_seconds=request_timeout,
        retry_count=0,
        allowed_hosts=crawl_config.allowed_hosts,
    )
    max_retry_count = max(0, min(retry_count, PDF_MAX_RETRIES))
    remaining_budget = max_pdf_documents
    while True:
        if remaining_budget is not None and remaining_budget <= 0:
            break
        claim_size = pdf_batch_size
        if remaining_budget is not None:
            claim_size = min(claim_size, remaining_budget)
        queued_documents = PdfDocumentRepository.claim_next_pending_batch(
            session=session,
            project_id=project_id,
            batch_size=claim_size,
        )
        if not queued_documents:
            break
        summary.batch_count += 1
        summary.queued_pdf_count += len(queued_documents)
        summary.selected_pdf_count += len(queued_documents)
        for pdf_document in queued_documents:
            summary.processed_pdf_count += 1
            fetch_result = pdf_service.fetch_and_parse(pdf_document.pdf_url)
            if isinstance(fetch_result, FailedPdfFetch):
                if _schedule_download_retry(
                    pdf_document=pdf_document,
                    result=fetch_result,
                    max_retry_count=max_retry_count,
                ):
                    summary.retry_pdf_count += 1
                    summary.retry_pending_pdf_count += 1
                    logger.warning(
                        "pdf_processing_retry_scheduled",
                        extra={
                            "project_id": str(project_id),
                            "pdf_url": fetch_result.pdf_url,
                            "error_message": fetch_result.error,
                            "retry_count": pdf_document.retry_count,
                            "next_retry_at": pdf_document.next_retry_at.isoformat()
                            if pdf_document.next_retry_at
                            else None,
                        },
                    )
                else:
                    PdfDocumentRepository.mark_failed(
                        pdf_document,
                        error=fetch_result.error,
                        checked_at=fetch_result.fetched_at,
                    )
                    summary.failed_pdf_count += 1
                    summary.download_error_pdf_count += 1
                    _record_terminal_failure_for_document(summary, str(pdf_document.id))
                    logger.warning(
                        "pdf_processing_failed",
                        extra={
                            "project_id": str(project_id),
                            "pdf_url": fetch_result.pdf_url,
                            "error_message": fetch_result.error,
                        },
                    )
                continue
            snapshot, created = PdfContentSnapshotRepository.create_if_changed(
                session=session,
                pdf_document_id=pdf_document.id,
                content_hash=fetch_result.content_hash,
                markdown_content=fetch_result.markdown_content,
                text_content=fetch_result.text_content,
                title=fetch_result.title,
                file_name=fetch_result.file_name,
                pdf_type=fetch_result.pdf_type,
                page_count=fetch_result.page_count,
                confidence=fetch_result.confidence,
                pages_needing_ocr=fetch_result.pages_needing_ocr,
                pages_ocr_processed=[],
                pages_with_tables=fetch_result.pages_with_tables,
                pages_with_columns=fetch_result.pages_with_columns,
                is_complex_layout=fetch_result.is_complex_layout,
                has_encoding_issues=fetch_result.has_encoding_issues,
                final_url=fetch_result.final_url,
                status_code=fetch_result.status_code,
                content_type=fetch_result.content_type,
                content_length=fetch_result.content_length,
                fetched_at=fetch_result.fetched_at,
                extractor_version="pdf-inspector-native-v1",
            )
            _save_native_snapshot_pages(session, snapshot.id, fetch_result)
            PdfDocumentRepository.mark_parsed(pdf_document, bool(fetch_result.pages_needing_ocr), fetch_result.fetched_at)
            summary.parsed_pdf_count += int(created)
            summary.newly_parsed_pdf_count += int(created)
            summary.unchanged_pdf_count += int(not created)
            summary.reused_snapshot_pdf_count += int(not created)
            summary.ocr_pending_pdf_count += int(bool(fetch_result.pages_needing_ocr))
            if not fetch_result.pages_needing_ocr:
                _normalize_pdf_snapshot(session, snapshot, summary)
        session.flush()
        if remaining_budget is not None:
            remaining_budget -= len(queued_documents)
    summary.remaining_pdf_count = _claimable_pending_pdf_count(session, project_id)
    summary.skipped_due_to_limit_count += summary.remaining_pdf_count
    _process_ocr_pending_pdfs(
        session=session,
        logger=logger,
        project_id=project_id,
        summary=summary,
        ocr_batch_size=ocr_batch_size,
        max_retry_count=max_retry_count,
    )
    return summary


def _schedule_download_retry(
    *,
    pdf_document: PdfDocument,
    result: FailedPdfFetch,
    max_retry_count: int,
) -> bool:
    if not _is_transient_pdf_failure(result) or pdf_document.retry_count >= max_retry_count:
        return False
    PdfDocumentRepository.mark_download_retry_pending(
        pdf_document,
        error=result.error,
        next_retry_at=_next_retry_at(result.fetched_at, pdf_document.retry_count),
    )
    return True


def _next_retry_at(fetched_at: datetime, current_retry_count: int) -> datetime:
    """Return the cooldown deadline for the retry that is about to be queued."""
    delay_seconds = PDF_RETRY_DELAYS_SECONDS[
        min(current_retry_count, len(PDF_RETRY_DELAYS_SECONDS) - 1)
    ]
    return fetched_at + timedelta(seconds=delay_seconds)


def _process_ocr_pending_pdfs(
    session: Session,
    logger: Logger | LoggerAdapter[Any],
    project_id: UUID,
    summary: PdfProcessingSummary,
    ocr_batch_size: int,
    max_retry_count: int,
) -> None:
    """Drain OCR_PENDING documents after native PDF extraction in the same Prefect run."""
    ocr_service = PdfOcrService()
    while True:
        documents = PdfDocumentRepository.claim_next_ocr_batch(
            session=session,
            project_id=project_id,
            batch_size=ocr_batch_size,
        )
        if not documents:
            break
        summary.ocr_batch_count += 1
        for pdf_document in documents:
            summary.ocr_processed_pdf_count += 1
            native_snapshot = PdfContentSnapshotRepository.find_latest_by_pdf_document_id(
                session=session,
                pdf_document_id=pdf_document.id,
            )
            if native_snapshot is None or not native_snapshot.content_hash:
                PdfDocumentRepository.mark_failed(
                    pdf_document,
                    error="No native PDF snapshot is available for OCR.",
                    checked_at=datetime.now(timezone.utc),
                )
                summary.ocr_failed_pdf_count += 1
                summary.ocr_error_pdf_count += 1
                _record_terminal_failure_for_document(summary, str(pdf_document.id))
                continue

            result = ocr_service.process(pdf_document.pdf_url, native_snapshot.content_hash)
            if isinstance(result, FailedPdfFetch):
                if _schedule_ocr_retry(
                    pdf_document=pdf_document,
                    result=result,
                    max_retry_count=max_retry_count,
                ):
                    summary.retry_pdf_count += 1
                    summary.retry_pending_pdf_count += 1
                    logger.warning(
                        "pdf_ocr_retry_scheduled",
                        extra={
                            "project_id": str(project_id),
                            "pdf_url": pdf_document.pdf_url,
                            "error_message": result.error,
                            "retry_count": pdf_document.retry_count,
                            "next_retry_at": pdf_document.next_retry_at.isoformat()
                            if pdf_document.next_retry_at
                            else None,
                        },
                    )
                else:
                    PdfDocumentRepository.mark_failed(
                        pdf_document,
                        error=result.error,
                        checked_at=result.fetched_at,
                    )
                    summary.ocr_failed_pdf_count += 1
                    summary.ocr_error_pdf_count += 1
                    _record_terminal_failure_for_document(summary, str(pdf_document.id))
                    logger.warning(
                        "pdf_ocr_failed",
                        extra={
                            "project_id": str(project_id),
                            "pdf_url": pdf_document.pdf_url,
                            "error_message": result.error,
                        },
                    )
                continue

            ocr_snapshot = _save_ocr_snapshot(
                session=session,
                pdf_document=pdf_document,
                native_snapshot=native_snapshot,
                result=result,
            )
            PdfDocumentRepository.mark_ocr_completed(
                pdf_document,
                checked_at=datetime.now(timezone.utc),
            )
            _normalize_pdf_snapshot(session, ocr_snapshot, summary)
        session.flush()
    summary.remaining_ocr_count = _claimable_ocr_pending_count(session, project_id)


def _schedule_ocr_retry(
    *,
    pdf_document: PdfDocument,
    result: FailedPdfFetch,
    max_retry_count: int,
) -> bool:
    if not _is_transient_pdf_failure(result) or pdf_document.retry_count >= max_retry_count:
        return False
    PdfDocumentRepository.mark_ocr_retry_pending(
        pdf_document,
        error=result.error,
        next_retry_at=_next_retry_at(result.fetched_at, pdf_document.retry_count),
    )
    return True


def _save_ocr_snapshot(
    session: Session,
    pdf_document: PdfDocument,
    native_snapshot: Any,
    result: OcrProcessedPdf,
) -> Any:
    snapshot, _ = PdfContentSnapshotRepository.create_if_changed(
        session=session,
        pdf_document_id=pdf_document.id,
        content_hash=native_snapshot.content_hash,
        markdown_content=result.markdown_content,
        text_content=result.text_content,
        title=native_snapshot.title,
        file_name=native_snapshot.file_name,
        pdf_type=native_snapshot.pdf_type,
        page_count=native_snapshot.page_count,
        confidence=native_snapshot.confidence,
        pages_needing_ocr=[],
        pages_ocr_processed=result.processed_pages,
        pages_with_tables=native_snapshot.pages_with_tables,
        pages_with_columns=native_snapshot.pages_with_columns,
        is_complex_layout=native_snapshot.is_complex_layout,
        has_encoding_issues=native_snapshot.has_encoding_issues,
        final_url=native_snapshot.final_url or pdf_document.pdf_url,
        status_code=native_snapshot.status_code,
        content_type=native_snapshot.content_type,
        content_length=native_snapshot.content_length or 0,
        fetched_at=datetime.now(timezone.utc),
        extractor_version=PDF_OCR_EXTRACTOR_VERSION,
    )
    PdfContentSnapshotPageRepository.create_many_if_empty(
        session,
        snapshot.id,
        [
            PdfSnapshotPageInput(
                page_number=page.page_number,
                source=page.source,
                raw_markdown=page.markdown_content,
                normalized_markdown=None,
                text_content=None,
                ocr_confidence=page.confidence,
                has_table=page.page_number in native_snapshot.pages_with_tables,
                has_columns=page.page_number in native_snapshot.pages_with_columns,
                normalization_warnings=[],
            )
            for page in result.pages
        ],
    )
    return snapshot


def _save_native_snapshot_pages(session: Session, snapshot_id: UUID, result: Any) -> None:
    PdfContentSnapshotPageRepository.create_many_if_empty(
        session,
        snapshot_id,
        [
            PdfSnapshotPageInput(
                page_number=page.page_number,
                source="native",
                raw_markdown=page.markdown_content,
                normalized_markdown=None,
                text_content=None,
                ocr_confidence=None,
                has_table=page.page_number in result.pages_with_tables,
                has_columns=page.page_number in result.pages_with_columns,
                normalization_warnings=["needs_ocr"] if page.needs_ocr else [],
            )
            for page in result.pages
        ],
    )


def _normalize_pdf_snapshot(
    session: Session,
    source_snapshot: Any,
    summary: PdfProcessingSummary,
) -> None:
    if not source_snapshot.content_hash or source_snapshot.pages_needing_ocr:
        return
    pages = PdfContentSnapshotPageRepository.find_by_snapshot_id(session, source_snapshot.id)
    if not pages:
        return
    normalizer = PdfMarkdownNormalizer()
    try:
        normalized = normalizer.normalize(
            [
                PdfSnapshotPageInput(
                    page_number=page.page_number,
                    source=page.source,
                    raw_markdown=page.raw_markdown,
                    normalized_markdown=page.normalized_markdown,
                    text_content=page.text_content,
                    ocr_confidence=page.ocr_confidence,
                    has_table=page.has_table,
                    has_columns=page.has_columns,
                    normalization_warnings=page.normalization_warnings,
                )
                for page in pages
            ]
        )
        snapshot, created = PdfContentSnapshotRepository.create_if_changed(
            session=session,
            pdf_document_id=source_snapshot.pdf_document_id,
            content_hash=source_snapshot.content_hash,
            markdown_content=normalized.markdown_content,
            text_content=normalized.text_content,
            title=source_snapshot.title,
            file_name=source_snapshot.file_name,
            pdf_type=source_snapshot.pdf_type,
            page_count=source_snapshot.page_count,
            confidence=source_snapshot.confidence,
            pages_needing_ocr=[],
            pages_ocr_processed=source_snapshot.pages_ocr_processed,
            pages_with_tables=source_snapshot.pages_with_tables,
            pages_with_columns=source_snapshot.pages_with_columns,
            is_complex_layout=source_snapshot.is_complex_layout,
            has_encoding_issues=source_snapshot.has_encoding_issues,
            final_url=source_snapshot.final_url or "",
            status_code=source_snapshot.status_code,
            content_type=source_snapshot.content_type,
            content_length=source_snapshot.content_length or 0,
            fetched_at=datetime.now(timezone.utc),
            extractor_version=f"{source_snapshot.extractor_version}+{PDF_MARKDOWN_NORMALIZER_VERSION}",
        )
        if created:
            PdfContentSnapshotPageRepository.create_many_if_empty(session, snapshot.id, normalized.pages)
            summary.normalized_pdf_count += 1
            summary.pages_normalized_count += len(normalized.pages)
        summary.llm_ready_pdf_count += 1
    except Exception:
        summary.normalization_failed_count += 1
        summary.normalization_error_pdf_count += 1
        _record_terminal_failure_for_document(summary, str(source_snapshot.pdf_document_id))
        logger.exception("pdf_markdown_normalization_failed", extra={"snapshot_id": str(source_snapshot.id)})


def _claimable_ocr_pending_count(session: Session, project_id: UUID) -> int:
    now = datetime.now(timezone.utc)
    return int(
        session.scalar(
            select(func.count())
            .select_from(PdfDocument)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
            .where(PdfDocument.status == PdfDocumentStatus.OCR_PENDING)
            .where(
                or_(
                    PdfDocument.next_retry_at.is_(None),
                    PdfDocument.next_retry_at <= now,
                )
            )
        )
        or 0
    )


def _is_transient_pdf_failure(result: FailedPdfFetch) -> bool:
    if result.status_code is None:
        return True
    return result.status_code in {408, 429} or result.status_code >= 500


def _pending_pdf_count(session: Session, project_id: UUID) -> int:
    return int(
        session.scalar(
            select(func.count())
            .select_from(PdfDocument)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
            .where(PdfDocument.status == PdfDocumentStatus.PENDING)
        )
        or 0
    )


def _claimable_pending_pdf_count(session: Session, project_id: UUID) -> int:
    now = datetime.now(timezone.utc)
    return int(
        session.scalar(
            select(func.count())
            .select_from(PdfDocument)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
            .where(PdfDocument.status == PdfDocumentStatus.PENDING)
            .where(
                or_(
                    PdfDocument.next_retry_at.is_(None),
                    PdfDocument.next_retry_at <= now,
                )
            )
        )
        or 0
    )


def _scheduled_retry_count(session: Session, project_id: UUID) -> int:
    now = datetime.now(timezone.utc)
    return int(
        session.scalar(
            select(func.count())
            .select_from(PdfDocument)
            .where(PdfDocument.project_id == project_id)
            .where(PdfDocument.is_within_project_limit.is_(True))
            .where(PdfDocument.status.in_((PdfDocumentStatus.PENDING, PdfDocumentStatus.OCR_PENDING)))
            .where(PdfDocument.next_retry_at > now)
        )
        or 0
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
    max_pdfs_per_page: int | None = None,
    pdf_batch_size: int = DEFAULT_PDF_BATCH_SIZE,
) -> None:
    logger.info(
        "pdf_processing_summary",
        extra={
            "project_id": str(project_id),
            "discovered_pdf_count": summary.discovered_pdf_count,
            "upserted_pdf_count": summary.upserted_pdf_count,
            "processed_pdf_count": summary.processed_pdf_count,
            "selected_pdf_count": summary.selected_pdf_count,
            "parsed_pdf_count": summary.parsed_pdf_count,
            "newly_parsed_pdf_count": summary.newly_parsed_pdf_count,
            "failed_pdf_count": summary.failed_pdf_count,
            "skipped_pdf_count": summary.skipped_pdf_count,
            "skipped_already_parsed_count": summary.skipped_already_parsed_count,
            "skipped_due_to_limit_count": summary.skipped_due_to_limit_count,
            "queued_pdf_count": summary.queued_pdf_count,
            "unchanged_pdf_count": summary.unchanged_pdf_count,
            "reused_snapshot_pdf_count": summary.reused_snapshot_pdf_count,
            "llm_ready_pdf_count": summary.llm_ready_pdf_count,
            "ocr_pending_pdf_count": summary.ocr_pending_pdf_count,
            "max_pdf_documents": max_pdf_documents,
            "max_pdfs_per_page": max_pdfs_per_page,
            "pdf_batch_size": pdf_batch_size,
            "batch_count": summary.batch_count,
            "pending_pdf_count": summary.pending_pdf_count,
            "remaining_pdf_count": summary.remaining_pdf_count,
            "retry_pdf_count": summary.retry_pdf_count,
            "retry_pending_pdf_count": summary.retry_pending_pdf_count,
            "download_error_pdf_count": summary.download_error_pdf_count,
            "ocr_error_pdf_count": summary.ocr_error_pdf_count,
            "normalization_error_pdf_count": summary.normalization_error_pdf_count,
            "terminal_failed_pdf_count": summary.terminal_failed_pdf_count,
        },
    )


def _log_sitemap_flow_completed(
    logger: Logger | LoggerAdapter[Any],
    project_id: UUID,
    processed_html_page_count: int,
) -> None:
    logger.info(
        "sitemap_flow_completed",
        extra={
            "project_id": str(project_id),
            "processed_html_page_count": processed_html_page_count,
        },
    )


def _source_page_id(
    source_page: URL | None,
) -> UUID | None:
    if source_page is None:
        return None

    return source_page.id
