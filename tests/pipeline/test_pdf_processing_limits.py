from __future__ import annotations

import logging
from contextlib import contextmanager
from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

import packages.core.db.models  # noqa: F401
from flows import sitemap_flow
from flows.sitemap.pdf_document_service import ExtractedPdfPage, ParsedPdfDocument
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
    discovery_service_type = mocker.patch.object(sitemap_flow, "UrlDiscoveryService")
    discovery_service_type.return_value.discover_pdf_links_for_pages.return_value = {}
    process_links = mocker.patch.object(
        sitemap_flow,
        "_process_discovered_pdf_links",
        return_value=sitemap_flow.PdfProcessingSummary(),
    )

    sitemap_flow.pdf_processing_flow.fn(project_id=project_id)

    scope_config = discovery_service_type.call_args.kwargs["scope_config"]
    assert scope_config.allowed_hosts == ("www.thws.de", "fiw.thws.de")
    discovery_kwargs = (
        discovery_service_type.return_value.discover_pdf_links_for_pages.call_args.kwargs
    )
    assert discovery_kwargs["timeout_seconds"] == 8
    assert discovery_kwargs["retry_count"] == 1
    assert discovery_kwargs["respect_robots_txt"] is False
    assert discovery_kwargs["max_pdfs"] == 7
    assert discovery_kwargs["max_pdfs_per_page"] == 2
    assert process_links.call_args.kwargs["max_pdf_documents"] == 7
    assert process_links.call_args.kwargs["max_pdfs_per_page"] == 2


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
