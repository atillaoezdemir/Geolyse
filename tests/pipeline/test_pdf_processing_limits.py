from __future__ import annotations

import logging
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from typing import Any, cast
from uuid import UUID, uuid4

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

import packages.core.db.models  # noqa: F401
from flows import sitemap_flow
from flows.sitemap.pdf_document_service import ExtractedPdfPage, FailedPdfFetch, ParsedPdfDocument
from flows.sitemap.pdf_ocr_service import OcrProcessedPage, OcrProcessedPdf
from flows.sitemap.url_discovery_service import DiscoveredPdfLink
from packages.core.crawl_config import ProjectCrawlConfig
from packages.core.db.models.Base import Base
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfDocument import PdfDocument, PdfDocumentStatus
from packages.core.db.models.PdfDocumentSource import PdfDocumentSource
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot


def test_queues_all_discovered_pdfs_and_drains_batches_in_one_run(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document("https://www.thws.de/docs/one.pdf"),
    )

    summary = _process(
        session,
        project_id,
        {source_page.url: source_page},
        [
            DiscoveredPdfLink(source_page_url=source_page.url, pdf_url="https://www.thws.de/docs/one.pdf"),
            DiscoveredPdfLink(source_page_url=source_page.url, pdf_url="https://www.thws.de/docs/two.pdf"),
        ],
        pdf_batch_size=1,
    )

    assert len(session.scalars(select(PdfDocument)).all()) == 2
    assert summary.batch_count == 2
    assert summary.processed_pdf_count == 2
    assert summary.remaining_pdf_count == 0
    assert fetch_and_parse.call_count == 2


def test_processes_new_pdf_in_same_run_when_autoflush_is_disabled(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    session.autoflush = False
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document("https://www.thws.de/docs/one.pdf"),
    )

    summary = _process(
        session,
        project_id,
        {source_page.url: source_page},
        [DiscoveredPdfLink(source_page_url=source_page.url, pdf_url="https://www.thws.de/docs/one.pdf")],
        pdf_batch_size=5,
    )

    assert summary.processed_pdf_count == 1
    assert fetch_and_parse.call_count == 1
    assert session.scalar(select(PdfContentSnapshot)) is not None


def test_same_pdf_from_two_pages_keeps_both_source_relationships(mocker) -> None:
    session, project_id, first_page = _create_session_with_project_and_page()
    second_page = URL(
        id=uuid4(),
        project_id=project_id,
        url="https://www.thws.de/bewerbung/",
        status=URLStatus.DONE,
    )
    session.add(second_page)
    mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document("https://www.thws.de/docs/shared.pdf"),
    )

    _process(
        session,
        project_id,
        {first_page.url: first_page, second_page.url: second_page},
        [
            DiscoveredPdfLink(
                source_page_url=first_page.url,
                pdf_url="https://www.thws.de/docs/shared.pdf",
                anchor_text="Handbook",
            ),
            DiscoveredPdfLink(
                source_page_url=second_page.url,
                pdf_url="https://www.thws.de/docs/shared.pdf",
                anchor_text="Download",
            ),
        ],
        pdf_batch_size=5,
    )

    assert len(session.scalars(select(PdfDocument)).all()) == 1
    sources = list(session.scalars(select(PdfDocumentSource)).all())
    assert {source.source_page_id for source in sources} == {first_page.id, second_page.id}


def test_same_hash_does_not_create_another_snapshot_but_changed_hash_does(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        side_effect=[
            _parsed_pdf_document("https://www.thws.de/docs/one.pdf", content_hash="hash-one"),
            _parsed_pdf_document("https://www.thws.de/docs/one.pdf", content_hash="hash-one"),
            _parsed_pdf_document("https://www.thws.de/docs/one.pdf", content_hash="hash-two"),
        ],
    )
    links = [DiscoveredPdfLink(source_page_url=source_page.url, pdf_url="https://www.thws.de/docs/one.pdf")]

    _process(session, project_id, {source_page.url: source_page}, links, pdf_batch_size=5)
    document = session.scalar(select(PdfDocument))
    assert document is not None
    document.status = PdfDocumentStatus.PENDING
    unchanged = _process(session, project_id, {source_page.url: source_page}, links, pdf_batch_size=5)
    document.status = PdfDocumentStatus.PENDING
    _process(session, project_id, {source_page.url: source_page}, links, pdf_batch_size=5)

    snapshots = list(session.scalars(select(PdfContentSnapshot)).all())
    assert len(snapshots) == 4
    assert sum("normalize-v1" in snapshot.extractor_version for snapshot in snapshots) == 2
    assert unchanged.unchanged_pdf_count == 1
    assert fetch_and_parse.call_count == 3


def test_ocr_required_pdf_is_completed_in_a_follow_up_ocr_batch(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document(
            "https://www.thws.de/docs/scanned.pdf",
            pages_needing_ocr=[2],
            pdf_type="scanned",
        ),
    )
    ocr_process = mocker.patch.object(
        sitemap_flow.PdfOcrService,
        "process",
        return_value=OcrProcessedPdf(
            markdown_content="# Document\n\nRecovered OCR text",
            text_content="Document Recovered OCR text",
            processed_pages=[2],
            pages=[
                OcrProcessedPage(
                    page_number=2,
                    source="ocr",
                    markdown_content="Recovered OCR text",
                    confidence=0.9,
                )
            ],
        ),
    )

    summary = _process(
        session,
        project_id,
        {source_page.url: source_page},
        [DiscoveredPdfLink(source_page_url=source_page.url, pdf_url="https://www.thws.de/docs/scanned.pdf")],
        pdf_batch_size=5,
    )

    document = session.scalar(select(PdfDocument))
    snapshots = list(session.scalars(select(PdfContentSnapshot)).all())
    assert document is not None
    assert document.status == PdfDocumentStatus.PARSED
    assert len(snapshots) == 3
    ocr_snapshot = next(snapshot for snapshot in snapshots if snapshot.pages_ocr_processed == [2])
    assert ocr_snapshot.pages_needing_ocr == []
    assert ocr_snapshot.is_complete is True
    assert summary.ocr_pending_pdf_count == 1
    assert summary.ocr_processed_pdf_count == 1
    assert summary.remaining_ocr_count == 0
    assert summary.normalized_pdf_count == 1
    normalized_snapshot = next(
        snapshot for snapshot in snapshots if "normalize-v1" in snapshot.extractor_version
    )
    assert "<!-- page: 2 | source: ocr -->" in (normalized_snapshot.markdown_content or "")
    assert ocr_process.call_count == 1


def test_transient_download_failure_is_requeued_and_processed_in_a_later_run(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    pdf_url = "https://www.thws.de/docs/retry.pdf"
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        side_effect=[
            _failed_pdf_fetch(pdf_url, status_code=503, error="Service unavailable"),
            _parsed_pdf_document(pdf_url),
        ],
    )
    links = [DiscoveredPdfLink(source_page_url=source_page.url, pdf_url=pdf_url)]

    first_summary = _process(
        session,
        project_id,
        {source_page.url: source_page},
        links,
        pdf_batch_size=5,
        retry_count=2,
    )

    document = session.scalar(select(PdfDocument))
    assert document is not None
    assert document.status == PdfDocumentStatus.PENDING
    assert document.retry_count == 1
    assert document.next_retry_at is not None
    assert first_summary.failed_pdf_count == 0
    assert first_summary.retry_pending_pdf_count == 1

    document.next_retry_at = datetime.now(timezone.utc) - timedelta(seconds=1)
    second_summary = _process(
        session,
        project_id,
        {source_page.url: source_page},
        links,
        pdf_batch_size=5,
        retry_count=2,
    )

    assert document.status == PdfDocumentStatus.PARSED
    assert document.next_retry_at is None
    assert second_summary.parsed_pdf_count == 1
    assert fetch_and_parse.call_count == 2


def test_permanent_download_failure_is_not_requeued(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    pdf_url = "https://www.thws.de/docs/missing.pdf"
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_failed_pdf_fetch(pdf_url, status_code=404, error="Not found"),
    )
    links = [DiscoveredPdfLink(source_page_url=source_page.url, pdf_url=pdf_url)]

    summary = _process(
        session,
        project_id,
        {source_page.url: source_page},
        links,
        pdf_batch_size=5,
        retry_count=2,
    )
    document = session.scalar(select(PdfDocument))

    assert document is not None
    assert document.status == PdfDocumentStatus.FAILED
    assert document.retry_count == 0
    assert document.next_retry_at is None
    assert summary.failed_pdf_count == 1

    _process(
        session,
        project_id,
        {source_page.url: source_page},
        links,
        pdf_batch_size=5,
        retry_count=2,
    )
    assert fetch_and_parse.call_count == 1


def test_transient_download_failure_becomes_terminal_after_retry_limit(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    pdf_url = "https://www.thws.de/docs/limited-retry.pdf"
    mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_failed_pdf_fetch(pdf_url, status_code=429, error="Rate limited"),
    )
    links = [DiscoveredPdfLink(source_page_url=source_page.url, pdf_url=pdf_url)]

    _process(
        session,
        project_id,
        {source_page.url: source_page},
        links,
        pdf_batch_size=5,
        retry_count=1,
    )
    document = session.scalar(select(PdfDocument))
    assert document is not None
    assert document.status == PdfDocumentStatus.PENDING
    assert document.retry_count == 1

    document.next_retry_at = datetime.now(timezone.utc) - timedelta(seconds=1)
    summary = _process(
        session,
        project_id,
        {source_page.url: source_page},
        links,
        pdf_batch_size=5,
        retry_count=1,
    )

    assert document.status == PdfDocumentStatus.FAILED
    assert document.retry_count == 1
    assert summary.failed_pdf_count == 1


def test_transient_ocr_failure_is_requeued_until_its_retry_time(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    pdf_url = "https://www.thws.de/docs/scanned-retry.pdf"
    mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document(pdf_url, pages_needing_ocr=[1], pdf_type="scanned"),
    )
    ocr_process = mocker.patch.object(
        sitemap_flow.PdfOcrService,
        "process",
        side_effect=[
            _failed_pdf_fetch(pdf_url, status_code=503, error="OCR service unavailable"),
            OcrProcessedPdf(
                markdown_content="# Document\\n\\nRecovered OCR text",
                text_content="Document Recovered OCR text",
                processed_pages=[1],
                pages=[
                    OcrProcessedPage(
                        page_number=1,
                        source="ocr",
                        markdown_content="Recovered OCR text",
                        confidence=0.9,
                    )
                ],
            ),
        ],
    )
    links = [DiscoveredPdfLink(source_page_url=source_page.url, pdf_url=pdf_url)]

    first_summary = _process(
        session,
        project_id,
        {source_page.url: source_page},
        links,
        pdf_batch_size=5,
        retry_count=2,
    )
    document = session.scalar(select(PdfDocument))
    assert document is not None
    assert document.status == PdfDocumentStatus.OCR_PENDING
    assert document.next_retry_at is not None
    assert first_summary.retry_pending_pdf_count == 1

    document.next_retry_at = datetime.now(timezone.utc) - timedelta(seconds=1)
    second_summary = _process(
        session,
        project_id,
        {source_page.url: source_page},
        [],
        pdf_batch_size=5,
        retry_count=2,
    )

    assert document.status == PdfDocumentStatus.PARSED
    assert second_summary.ocr_processed_pdf_count == 1
    assert ocr_process.call_count == 2


def test_discovers_pdf_links_from_stored_html_without_refetching() -> None:
    session, _, source_page = _create_session_with_project_and_page()
    session.add(
        URLContentSnapshot(
            id=uuid4(),
            url_id=source_page.id,
            raw_html='<a href="/docs/handbook.pdf">Handbook</a>',
            text_content="Handbook",
            source_hash="a" * 64,
            extractor_version="test",
            is_complete=True,
            fetched_at=datetime.now(timezone.utc),
        )
    )

    links_by_page = sitemap_flow._discover_pdf_links_from_snapshots(
        session=session,
        source_pages=[source_page],
        crawl_config=ProjectCrawlConfig(
            allowed_hosts=("www.thws.de",),
            respect_robots_txt=False,
        ),
    )

    assert links_by_page[source_page.url][0].pdf_url == "https://www.thws.de/docs/handbook.pdf"


def test_pdf_processing_discovers_snapshot_link_once_and_creates_source(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    pdf_url = "https://www.thws.de/docs/handbook.pdf"
    session.add(
        URLContentSnapshot(
            id=uuid4(),
            url_id=source_page.id,
            raw_html='<a href="/docs/handbook.pdf">Handbook</a>',
            text_content="Handbook",
            source_hash="a" * 64,
            extractor_version="test",
            is_complete=True,
            fetched_at=datetime.now(timezone.utc),
        )
    )
    session.flush()

    @contextmanager
    def session_context():
        yield session

    mocker.patch.object(sitemap_flow, "get_session", side_effect=session_context)
    mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document(pdf_url),
    )
    refetch_discovery = mocker.patch.object(
        sitemap_flow.UrlDiscoveryService,
        "discover_pdf_links_for_pages",
    )

    metrics = sitemap_flow.pdf_processing_flow.fn(project_id=project_id)

    document = session.scalar(select(PdfDocument))
    source = session.scalar(select(PdfDocumentSource))
    assert document is not None
    assert document.pdf_url == pdf_url
    assert source is not None
    assert source.source_page_id == source_page.id
    assert metrics["discovered_pdf_count"] == 1
    refetch_discovery.assert_not_called()


def test_snapshot_pdf_discovery_reuses_head_results_across_pages(mocker) -> None:
    session, project_id, first_page = _create_session_with_project_and_page()
    second_page = URL(
        id=uuid4(),
        project_id=project_id,
        url="https://www.thws.de/kontakt/",
        status=URLStatus.DONE,
    )
    session.add(second_page)
    shared_html = '<a href="/download/handbook">Download handbook</a>'
    session.add_all(
        [
            URLContentSnapshot(
                id=uuid4(),
                url_id=page.id,
                raw_html=shared_html,
                text_content="Handbook",
                source_hash=str(index) * 64,
                extractor_version="test",
                is_complete=True,
                fetched_at=datetime.now(timezone.utc),
            )
            for index, page in enumerate((first_page, second_page), start=1)
        ]
    )
    session.flush()
    head_check = mocker.patch.object(
        sitemap_flow.UrlDiscoveryService,
        "_is_pdf_content_type",
        return_value=True,
    )

    links_by_page = sitemap_flow._discover_pdf_links_from_snapshots(
        session=session,
        source_pages=[first_page, second_page],
        crawl_config=ProjectCrawlConfig(
            allowed_hosts=("www.thws.de",),
            max_pdfs=10,
            respect_robots_txt=False,
        ),
    )

    assert head_check.call_count == 1
    assert links_by_page[first_page.url][0].pdf_url == "https://www.thws.de/download/handbook"
    assert links_by_page[second_page.url][0].pdf_url == "https://www.thws.de/download/handbook"


def _process(
    session: Session,
    project_id: UUID,
    source_pages: dict[str, URL],
    links: list[DiscoveredPdfLink],
    pdf_batch_size: int,
    retry_count: int = 2,
):
    return sitemap_flow._process_discovered_pdf_links(
        session=session,
        logger=logging.getLogger(__name__),
        project_id=project_id,
        source_pages_by_url=source_pages,
        pdf_links=links,
        process_pdfs=True,
        max_pdf_documents=None,
        max_pdfs_per_page=10,
        pdf_batch_size=pdf_batch_size,
        retry_count=retry_count,
    )


def test_pdf_processing_flow_uses_project_crawl_config(mocker) -> None:
    session, project_id, _ = _create_session_with_project_and_page()
    project = session.get(Project, project_id)
    assert project is not None
    project.allowed_hosts = ["www.thws.de", "fiw.thws.de"]
    project.max_pdfs = 7
    project.max_pdfs_per_page = 2
    project.respect_robots_txt = False
    project.request_timeout = 8
    project.retry_count = 1
    session.commit()

    @contextmanager
    def session_context():
        yield session

    mocker.patch.object(sitemap_flow, "get_session", side_effect=session_context)
    metrics = sitemap_flow.pdf_processing_flow.fn(project_id=project_id)

    assert metrics["processed_pdf_count"] == 0


def test_pdf_task_flow_processes_bounded_batches_and_records_task_metrics(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    session.add(
        URLContentSnapshot(
            id=uuid4(),
            url_id=source_page.id,
            raw_html='<a href="/docs/one.pdf">One</a><a href="/docs/two.pdf">Two</a>',
            text_content="PDF links",
            source_hash="a" * 64,
            extractor_version="test",
            is_complete=True,
            fetched_at=datetime.now(timezone.utc),
        )
    )
    session.commit()

    @contextmanager
    def session_context():
        yield session

    mocker.patch.object(sitemap_flow, "get_session", side_effect=session_context)
    mocker.patch.object(
        sitemap_flow.UrlDiscoveryService,
        "discover_pdf_links_from_html",
        return_value=[
            DiscoveredPdfLink(source_page_url=source_page.url, pdf_url="https://www.thws.de/docs/one.pdf"),
            DiscoveredPdfLink(source_page_url=source_page.url, pdf_url="https://www.thws.de/docs/two.pdf"),
        ],
    )
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        side_effect=[
            _parsed_pdf_document("https://www.thws.de/docs/one.pdf", content_hash="one"),
            _parsed_pdf_document(
                "https://www.thws.de/docs/two.pdf",
                content_hash="two",
                pages_needing_ocr=[1],
                pdf_type="scanned",
            ),
        ],
    )
    ocr_process = mocker.patch.object(
        sitemap_flow.PdfOcrService,
        "process",
        return_value=OcrProcessedPdf(
            markdown_content="# OCR",
            text_content="OCR",
            processed_pages=[1],
            pages=[
                OcrProcessedPage(
                    page_number=1,
                    source="ocr",
                    markdown_content="OCR",
                    confidence=0.99,
                )
            ],
        ),
    )
    mocker.patch.object(
        sitemap_flow,
        "_prefect_provenance",
        return_value={"prefect_flow_run_id": "flow-1", "prefect_task_run_id": "task-1"},
    )

    metrics = sitemap_flow.pdf_processing_flow.fn(
        project_id=project_id,
        max_pdf_documents=2,
        pdf_batch_size=1,
    )

    assert [call.args[0] for call in fetch_and_parse.call_args_list] == [
        "https://www.thws.de/docs/one.pdf",
        "https://www.thws.de/docs/two.pdf",
    ]
    assert metrics["pdf_batch_count"] == 2
    assert metrics["normalized_pdf_count"] == 2
    assert metrics["selected_pdf_count"] == 2
    assert metrics["newly_parsed_pdf_count"] == 2
    assert metrics["reused_snapshot_pdf_count"] == 0
    assert metrics["llm_ready_pdf_count"] == 2
    assert ocr_process.call_args.args[0] == "https://www.thws.de/docs/two.pdf"
    document_metrics = metrics["document_metrics"]
    assert isinstance(document_metrics, list)
    assert len(document_metrics) == 2
    assert all(item["prefect_flow_run_id"] == "flow-1" for item in document_metrics)
    assert all(item["tasks"]["parse"]["prefect_task_run_id"] == "task-1" for item in document_metrics)
    assert all("normalize" in item["tasks"] for item in document_metrics)
    assert "ocr" not in document_metrics[0]["tasks"]
    assert "ocr" in document_metrics[1]["tasks"]
    assert {item["snapshot_outcome"] for item in document_metrics} == {"new"}
    assert all(item["llm_ready"] is True for item in document_metrics)


def test_pdf_task_flow_isolates_parse_failure_from_other_documents(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    session.add(
        URLContentSnapshot(
            id=uuid4(),
            url_id=source_page.id,
            raw_html='<a href="/docs/fail.pdf">Fail</a><a href="/docs/ok.pdf">OK</a>',
            text_content="PDF links",
            source_hash="b" * 64,
            extractor_version="test",
            is_complete=True,
            fetched_at=datetime.now(timezone.utc),
        )
    )
    session.commit()

    @contextmanager
    def session_context():
        yield session

    mocker.patch.object(sitemap_flow, "get_session", side_effect=session_context)
    mocker.patch.object(
        sitemap_flow.UrlDiscoveryService,
        "discover_pdf_links_from_html",
        return_value=[
            DiscoveredPdfLink(source_page_url=source_page.url, pdf_url="https://www.thws.de/docs/fail.pdf"),
            DiscoveredPdfLink(source_page_url=source_page.url, pdf_url="https://www.thws.de/docs/ok.pdf"),
        ],
    )
    mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        side_effect=[
            _failed_pdf_fetch("https://www.thws.de/docs/fail.pdf", status_code=404, error="missing"),
            _parsed_pdf_document("https://www.thws.de/docs/ok.pdf", content_hash="ok"),
        ],
    )

    metrics = sitemap_flow.pdf_processing_flow.fn(
        project_id=project_id,
        max_pdf_documents=2,
        pdf_batch_size=2,
    )

    assert metrics["failed_pdf_count"] == 1
    assert metrics["normalized_pdf_count"] == 1
    assert metrics["download_error_pdf_count"] == 1
    assert metrics["terminal_failed_pdf_count"] == 1
    assert metrics["llm_ready_pdf_count"] == 1
    document_metric_items = cast(list[dict[str, Any]], metrics["document_metrics"])
    document_metrics = {item["pdf_url"]: item for item in document_metric_items}
    failed = document_metrics["https://www.thws.de/docs/fail.pdf"]
    successful = document_metrics["https://www.thws.de/docs/ok.pdf"]
    assert failed["status"] == "failed"
    assert failed["error_category"] == "download"
    assert failed["llm_ready"] is False
    assert "normalize" not in failed["tasks"]
    assert successful["status"] == "normalized"
    assert "normalize" in successful["tasks"]


def test_pdf_task_flow_records_reused_snapshots_as_llm_ready(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    pdf_url = "https://www.thws.de/docs/reused.pdf"
    session.add(
        URLContentSnapshot(
            id=uuid4(),
            url_id=source_page.id,
            raw_html='<a href="/docs/reused.pdf">Reused</a>',
            text_content="PDF links",
            source_hash="c" * 64,
            extractor_version="test",
            is_complete=True,
            fetched_at=datetime.now(timezone.utc),
        )
    )
    session.commit()

    @contextmanager
    def session_context():
        yield session

    mocker.patch.object(sitemap_flow, "get_session", side_effect=session_context)
    mocker.patch.object(
        sitemap_flow.UrlDiscoveryService,
        "discover_pdf_links_from_html",
        return_value=[DiscoveredPdfLink(source_page_url=source_page.url, pdf_url=pdf_url)],
    )
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document(pdf_url, content_hash="same-content"),
    )

    first = sitemap_flow.pdf_processing_flow.fn(project_id=project_id, max_pdf_documents=1)
    document = session.scalar(select(PdfDocument))
    assert document is not None
    document.status = PdfDocumentStatus.PENDING
    session.commit()
    second = sitemap_flow.pdf_processing_flow.fn(project_id=project_id, max_pdf_documents=1)

    assert first["newly_parsed_pdf_count"] == 1
    assert second["selected_pdf_count"] == 1
    assert second["newly_parsed_pdf_count"] == 0
    assert second["reused_snapshot_pdf_count"] == 1
    assert second["llm_ready_pdf_count"] == 1
    second_document_metrics = cast(list[dict[str, Any]], second["document_metrics"])
    assert second_document_metrics[0]["snapshot_outcome"] == "reused"
    assert second_document_metrics[0]["llm_ready"] is True
    assert fetch_and_parse.call_count == 2


def test_pdf_task_flow_records_ocr_terminal_error_in_run_metrics(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    pdf_url = "https://www.thws.de/docs/scanned.pdf"
    session.add(
        URLContentSnapshot(
            id=uuid4(),
            url_id=source_page.id,
            raw_html='<a href="/docs/scanned.pdf">Scanned</a>',
            text_content="PDF links",
            source_hash="d" * 64,
            extractor_version="test",
            is_complete=True,
            fetched_at=datetime.now(timezone.utc),
        )
    )
    session.commit()

    @contextmanager
    def session_context():
        yield session

    mocker.patch.object(sitemap_flow, "get_session", side_effect=session_context)
    mocker.patch.object(
        sitemap_flow.UrlDiscoveryService,
        "discover_pdf_links_from_html",
        return_value=[DiscoveredPdfLink(source_page_url=source_page.url, pdf_url=pdf_url)],
    )
    mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document(pdf_url, pages_needing_ocr=[1], pdf_type="scanned"),
    )
    mocker.patch.object(
        sitemap_flow.PdfOcrService,
        "process",
        return_value=_failed_pdf_fetch(pdf_url, status_code=404, error="OCR source missing"),
    )

    metrics = sitemap_flow.pdf_processing_flow.fn(project_id=project_id, max_pdf_documents=1)

    assert metrics["ocr_error_pdf_count"] == 1
    assert metrics["terminal_failed_pdf_count"] == 1
    assert metrics["llm_ready_pdf_count"] == 0
    document_metrics = cast(list[dict[str, Any]], metrics["document_metrics"])
    assert document_metrics[0]["error_category"] == "ocr"


def test_pdf_task_flow_records_normalization_terminal_error_in_run_metrics(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    pdf_url = "https://www.thws.de/docs/normalization-fail.pdf"
    session.add(
        URLContentSnapshot(
            id=uuid4(),
            url_id=source_page.id,
            raw_html='<a href="/docs/normalization-fail.pdf">Broken</a>',
            text_content="PDF links",
            source_hash="e" * 64,
            extractor_version="test",
            is_complete=True,
            fetched_at=datetime.now(timezone.utc),
        )
    )
    session.commit()

    @contextmanager
    def session_context():
        yield session

    mocker.patch.object(sitemap_flow, "get_session", side_effect=session_context)
    mocker.patch.object(
        sitemap_flow.UrlDiscoveryService,
        "discover_pdf_links_from_html",
        return_value=[DiscoveredPdfLink(source_page_url=source_page.url, pdf_url=pdf_url)],
    )
    mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document(pdf_url),
    )
    mocker.patch.object(
        sitemap_flow.PdfMarkdownNormalizer,
        "normalize",
        side_effect=ValueError("invalid PDF markdown"),
    )

    metrics = sitemap_flow.pdf_processing_flow.fn(project_id=project_id, max_pdf_documents=1)

    assert metrics["normalization_error_pdf_count"] == 1
    assert metrics["terminal_failed_pdf_count"] == 1
    assert metrics["llm_ready_pdf_count"] == 0
    document_metrics = cast(list[dict[str, Any]], metrics["document_metrics"])
    assert document_metrics[0]["error_category"] == "normalization"


def test_pdf_task_flow_counts_only_retries_scheduled_in_the_current_run(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    current_pdf_url = "https://www.thws.de/docs/current-retry.pdf"
    session.add_all(
        [
            URLContentSnapshot(
                id=uuid4(),
                url_id=source_page.id,
                raw_html='<a href="/docs/current-retry.pdf">Retry</a>',
                text_content="PDF links",
                source_hash="f" * 64,
                extractor_version="test",
                is_complete=True,
                fetched_at=datetime.now(timezone.utc),
            ),
            PdfDocument(
                id=uuid4(),
                project_id=project_id,
                pdf_url="https://www.thws.de/docs/previous-retry.pdf",
                status=PdfDocumentStatus.PENDING,
                retry_count=1,
                next_retry_at=datetime.now(timezone.utc) + timedelta(hours=1),
            ),
        ]
    )
    session.commit()

    @contextmanager
    def session_context():
        yield session

    mocker.patch.object(sitemap_flow, "get_session", side_effect=session_context)
    mocker.patch.object(
        sitemap_flow.UrlDiscoveryService,
        "discover_pdf_links_from_html",
        return_value=[DiscoveredPdfLink(source_page_url=source_page.url, pdf_url=current_pdf_url)],
    )
    mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_failed_pdf_fetch(current_pdf_url, status_code=503, error="Service unavailable"),
    )

    metrics = sitemap_flow.pdf_processing_flow.fn(project_id=project_id, max_pdf_documents=1)

    assert metrics["selected_pdf_count"] == 1
    assert metrics["retry_pending_pdf_count"] == 1
    assert metrics["terminal_failed_pdf_count"] == 0
    document_metrics = cast(list[dict[str, Any]], metrics["document_metrics"])
    assert document_metrics[0]["retry_pending"] is True


def _create_session_with_project_and_page(
    source_page_url: str = "https://www.thws.de/studium/",
) -> tuple[Session, UUID, URL]:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)()
    project = Project(
        id=uuid4(),
        name="THWS",
        domain="www.thws.de",
        base_url="https://www.thws.de",
        website_url="https://www.thws.de",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=[],
        data_sources=[],
    )
    source_page = URL(
        id=uuid4(),
        project_id=project.id,
        url=source_page_url,
        status=URLStatus.DONE,
    )
    session.add_all([project, source_page])
    session.commit()
    return session, project.id, source_page


def _parsed_pdf_document(
    pdf_url: str,
    *,
    content_hash: str = "hash",
    pages_needing_ocr: list[int] | None = None,
    pdf_type: str = "text_based",
) -> ParsedPdfDocument:
    return ParsedPdfDocument(
        pdf_url=pdf_url,
        final_url=pdf_url,
        file_name="one.pdf",
        status_code=200,
        content_type="application/pdf",
        content_length=100,
        content_hash=content_hash,
        title="Document",
        markdown_content="# Document\n\nParsed text",
        text_content="Document Parsed text",
        pdf_type=pdf_type,
        page_count=1,
        confidence=0.99,
        pages_needing_ocr=pages_needing_ocr or [],
        pages_with_tables=[],
        pages_with_columns=[],
        is_complex_layout=False,
        has_encoding_issues=False,
        pages=[ExtractedPdfPage(page_number=1, markdown_content="# Document\n\nParsed text", needs_ocr=False)],
        fetched_at=datetime.now(timezone.utc),
    )


def _failed_pdf_fetch(pdf_url: str, *, status_code: int | None, error: str) -> FailedPdfFetch:
    return FailedPdfFetch(
        pdf_url=pdf_url,
        status_code=status_code,
        content_type="application/pdf",
        content_length=100,
        file_name="failed.pdf",
        error=error,
        fetched_at=datetime.now(timezone.utc),
    )
