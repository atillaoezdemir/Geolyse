from __future__ import annotations

import logging
from contextlib import contextmanager
from datetime import datetime, timezone
from uuid import UUID, uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import packages.core.db.models  # noqa: F401
from flows.sitemap.pdf_document_service import ParsedPdfDocument
from flows.sitemap.url_discovery_service import DiscoveredPdfLink
from packages.core.crawl_config import ProjectCrawlConfig
from packages.core.db.models.Base import Base
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.repositories.PdfDocumentRepository import PdfDocumentRepository
from flows import sitemap_flow


def test_disables_pdf_processing(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
    )

    summary = sitemap_flow._process_discovered_pdf_links(
        session=session,
        logger=logging.getLogger(__name__),
        project_id=project_id,
        source_pages_by_url={source_page.url: source_page},
        pdf_links=[
            DiscoveredPdfLink(
                source_page_url=source_page.url,
                pdf_url="https://www.thws.de/docs/one.pdf",
            )
        ],
        process_pdfs=False,
        max_pdf_documents=10,
        max_pdfs_per_page=3,
    )

    assert summary.discovered_pdf_count == 1
    assert summary.processed_pdf_count == 0
    assert summary.skipped_pdf_count == 1
    fetch_and_parse.assert_not_called()


def test_limits_total_processed_pdfs(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document("https://www.thws.de/docs/one.pdf"),
    )

    summary = sitemap_flow._process_discovered_pdf_links(
        session=session,
        logger=logging.getLogger(__name__),
        project_id=project_id,
        source_pages_by_url={source_page.url: source_page},
        pdf_links=[
            DiscoveredPdfLink(
                source_page_url=source_page.url,
                pdf_url="https://www.thws.de/docs/one.pdf",
            ),
            DiscoveredPdfLink(
                source_page_url=source_page.url,
                pdf_url="https://www.thws.de/docs/two.pdf",
            ),
        ],
        process_pdfs=True,
        max_pdf_documents=1,
        max_pdfs_per_page=3,
    )

    assert summary.processed_pdf_count == 1
    assert summary.upserted_pdf_count == 1
    assert summary.skipped_due_to_limit_count == 1
    assert fetch_and_parse.call_count == 1


def test_total_pdf_limit_processes_high_priority_pdf_first(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page(
        source_page_url="https://fiw.thws.de/studienangebot/",
    )
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        side_effect=lambda pdf_url: _parsed_pdf_document(pdf_url),
    )

    summary = sitemap_flow._process_discovered_pdf_links(
        session=session,
        logger=logging.getLogger(__name__),
        project_id=project_id,
        source_pages_by_url={source_page.url: source_page},
        pdf_links=[
            DiscoveredPdfLink(
                source_page_url="https://www.thws.de/generic/",
                pdf_url="https://www.thws.de/docs/low.pdf",
                source_priority=60,
            ),
            DiscoveredPdfLink(
                source_page_url=source_page.url,
                pdf_url="https://www.thws.de/docs/high.pdf",
                source_priority=20,
            ),
        ],
        process_pdfs=True,
        max_pdf_documents=1,
        max_pdfs_per_page=10,
    )

    assert summary.processed_pdf_count == 1
    assert fetch_and_parse.call_args_list[0].args == ("https://www.thws.de/docs/high.pdf",)


def test_duplicate_pdf_retains_highest_source_priority() -> None:
    prioritized_links = sitemap_flow._prioritize_pdf_links(
        [
            DiscoveredPdfLink(
                source_page_url="https://www.thws.de/generic/",
                pdf_url="https://www.thws.de/docs/shared.pdf#page=2",
                source_priority=60,
            ),
            DiscoveredPdfLink(
                source_page_url="https://fiw.thws.de/studienangebot/",
                pdf_url="https://www.thws.de/docs/shared.pdf",
                source_priority=20,
            ),
        ],
        crawl_config=ProjectCrawlConfig(
            allowed_hosts=("www.thws.de", "fiw.thws.de"),
            respect_robots_txt=False,
        ),
    )

    assert len(prioritized_links) == 1
    assert prioritized_links[0].pdf_url == "https://www.thws.de/docs/shared.pdf"
    assert prioritized_links[0].source_page_url == "https://fiw.thws.de/studienangebot/"
    assert prioritized_links[0].source_priority == 20


def test_limits_pdfs_per_page(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document("https://www.thws.de/docs/one.pdf"),
    )

    summary = sitemap_flow._process_discovered_pdf_links(
        session=session,
        logger=logging.getLogger(__name__),
        project_id=project_id,
        source_pages_by_url={source_page.url: source_page},
        pdf_links=[
            DiscoveredPdfLink(
                source_page_url=source_page.url,
                pdf_url="https://www.thws.de/docs/one.pdf",
            ),
            DiscoveredPdfLink(
                source_page_url=source_page.url,
                pdf_url="https://www.thws.de/docs/two.pdf",
            ),
        ],
        process_pdfs=True,
        max_pdf_documents=10,
        max_pdfs_per_page=1,
    )

    assert summary.processed_pdf_count == 1
    assert summary.skipped_due_to_limit_count == 1
    assert fetch_and_parse.call_count == 1


def test_skips_already_parsed_pdf(mocker) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    pdf_document = PdfDocumentRepository.upsert_discovered(
        session=session,
        project_id=project_id,
        source_page_id=source_page.id,
        source_page_url=source_page.url,
        pdf_url="https://www.thws.de/docs/one.pdf",
        anchor_text=None,
    )
    pdf_document.content_hash = "abc123"
    pdf_document.extracted_text = "already parsed text"
    pdf_document.error = None
    session.commit()
    fetch_and_parse = mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
    )

    summary = sitemap_flow._process_discovered_pdf_links(
        session=session,
        logger=logging.getLogger(__name__),
        project_id=project_id,
        source_pages_by_url={source_page.url: source_page},
        pdf_links=[
            DiscoveredPdfLink(
                source_page_url=source_page.url,
                pdf_url="https://www.thws.de/docs/one.pdf",
            )
        ],
        process_pdfs=True,
        max_pdf_documents=10,
        max_pdfs_per_page=3,
    )

    assert summary.skipped_already_parsed_count == 1
    fetch_and_parse.assert_not_called()


def test_pdf_processing_summary_log_includes_useful_keys(caplog) -> None:
    project_id = uuid4()
    summary = sitemap_flow.PdfProcessingSummary(
        discovered_pdf_count=2,
        upserted_pdf_count=2,
        processed_pdf_count=1,
        parsed_pdf_count=1,
    )

    with caplog.at_level(logging.INFO):
        sitemap_flow._log_pdf_processing_summary(
            logger=logging.getLogger("test_pdf_processing_summary"),
            project_id=project_id,
            summary=summary,
            max_pdf_documents=10,
            max_pdfs_per_page=3,
        )

    record = next(record for record in caplog.records if record.msg == "pdf_processing_summary")

    assert record.project_id == str(project_id)
    assert record.discovered_pdf_count == 2
    assert record.upserted_pdf_count == 2
    assert record.processed_pdf_count == 1
    assert record.max_pdf_documents == 10
    assert record.max_pdfs_per_page == 3


def test_page_pdf_links_found_log_groups_and_truncates_pdfs(caplog) -> None:
    _, project_id, source_page = _create_session_with_project_and_page()
    pdf_links = [
        DiscoveredPdfLink(
            source_page_url=source_page.url,
            pdf_url=f"https://www.thws.de/docs/{index}.pdf",
            anchor_text=f"PDF {index}",
        )
        for index in range(12)
    ]

    with caplog.at_level(logging.INFO):
        sitemap_flow._log_page_pdf_links_found(
            logger=logging.getLogger("test_page_pdf_links_found"),
            project_id=project_id,
            source_pages_by_url={source_page.url: source_page},
            h1_by_page_url={source_page.url: "Study"},
            pdf_links_by_page_url={source_page.url: pdf_links},
        )

    record = next(record for record in caplog.records if record.msg == "page_pdf_links_found")

    assert record.project_id == str(project_id)
    assert record.source_page_url == source_page.url
    assert record.source_page_id == str(source_page.id)
    assert record.h1 == "Study"
    assert record.pdf_count == 12
    assert len(record.pdfs) == 10
    assert record.pdfs[0] == {
        "pdf_url": "https://www.thws.de/docs/0.pdf",
        "file_name": "0.pdf",
        "anchor_text": "PDF 0",
    }


def test_verbose_pdf_logging_promotes_pdf_details_to_info(mocker, caplog) -> None:
    session, project_id, source_page = _create_session_with_project_and_page()
    mocker.patch.object(
        sitemap_flow.PdfDocumentService,
        "fetch_and_parse",
        return_value=_parsed_pdf_document("https://www.thws.de/docs/one.pdf"),
    )

    with caplog.at_level(logging.INFO):
        sitemap_flow._process_discovered_pdf_links(
            session=session,
            logger=logging.getLogger("test_verbose_pdf_logging"),
            project_id=project_id,
            source_pages_by_url={source_page.url: source_page},
            pdf_links=[
                DiscoveredPdfLink(
                    source_page_url=source_page.url,
                    pdf_url="https://www.thws.de/docs/one.pdf",
                )
            ],
            process_pdfs=True,
            max_pdf_documents=10,
            max_pdfs_per_page=3,
            verbose_pdf_logging=True,
        )

    assert any(record.msg == "pdf_fetch_started" for record in caplog.records)


def test_sitemap_flow_completed_log_includes_final_counts(caplog) -> None:
    project_id = uuid4()
    summary = sitemap_flow.PdfProcessingSummary(
        discovered_pdf_count=3,
        parsed_pdf_count=2,
        failed_pdf_count=1,
    )

    with caplog.at_level(logging.INFO):
        sitemap_flow._log_sitemap_flow_completed(
            logger=logging.getLogger("test_sitemap_flow_completed"),
            project_id=project_id,
            processed_html_page_count=4,
            summary=summary,
        )

    record = next(record for record in caplog.records if record.msg == "sitemap_flow_completed")

    assert record.project_id == str(project_id)
    assert record.processed_html_page_count == 4
    assert record.discovered_pdf_count == 3
    assert record.parsed_pdf_count == 2
    assert record.failed_pdf_count == 1


def test_flow_logger_uses_prefect_run_logger_when_context_exists(mocker) -> None:
    prefect_logger = mocker.Mock()
    mocker.patch.object(sitemap_flow, "get_run_logger", return_value=prefect_logger)

    assert sitemap_flow._get_flow_logger() is prefect_logger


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
    session_factory = sessionmaker(bind=engine)
    session = session_factory()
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
    session.add(project)
    session.add(source_page)
    session.commit()

    return session, project.id, source_page


def _parsed_pdf_document(
    pdf_url: str,
) -> ParsedPdfDocument:
    return ParsedPdfDocument(
        pdf_url=pdf_url,
        file_name="one.pdf",
        status_code=200,
        content_type="application/pdf",
        content_length=100,
        content_hash="hash",
        title=None,
        extracted_text="parsed text",
        first_500_words="parsed text",
        fetched_at=datetime.now(timezone.utc),
    )
