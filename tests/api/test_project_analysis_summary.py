from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from uuid import uuid4

from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfDocument import PdfDocument, PdfDocumentStatus
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.URL import URL, URLStatus
from packages.core.pipeline_runs import PipelineRunStatus
from services.api.src.project import services


def test_project_analysis_summary_uses_persisted_content_and_run_data(
    db_session,
    mocker,
) -> None:
    now = datetime(2026, 8, 23, 12, 0, tzinfo=timezone.utc)
    project = Project(
        name="THWS",
        domain="www.thws.de",
        base_url="https://www.thws.de",
        website_url="https://www.thws.de",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=["study"],
        data_sources=[],
        allowed_hosts=["www.thws.de"],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
    db_session.add(project)
    db_session.flush()
    done_url = URL(
        project_id=project.id,
        url="https://www.thws.de/studium/",
        status=URLStatus.DONE,
        last_crawled=now,
    )
    failed_url = URL(
        project_id=project.id,
        url="https://www.thws.de/missing/",
        status=URLStatus.FAILED,
    )
    db_session.add_all([done_url, failed_url])
    db_session.flush()
    parsed_pdf = PdfDocument(
        project_id=project.id,
        pdf_url="https://www.thws.de/one.pdf",
        status=PdfDocumentStatus.PARSED,
    )
    failed_pdf = PdfDocument(
        project_id=project.id,
        pdf_url="https://www.thws.de/two.pdf",
        status=PdfDocumentStatus.FAILED,
        error="parse failed",
    )
    db_session.add_all([parsed_pdf, failed_pdf])
    db_session.flush()
    db_session.add_all(
        [
            PdfContentSnapshot(
                pdf_document_id=parsed_pdf.id,
                content_hash="hash",
                extractor_version="test",
                fetched_at=now,
            ),
            LLMPageEvaluationRun(
                project_id=project.id,
                url_id=done_url.id,
                page_url=done_url.url,
                content_snapshot="content",
                status="completed",
                provider="gemini",
                model="gemini-test",
                trigger_source="test",
                gaps=[],
                recommendations=[],
                started_at=now,
                finished_at=now,
            ),
            PipelineRun(
                pipeline_name="project-analysis",
                status=PipelineRunStatus.SUCCEEDED,
                project_id=project.id,
                urls_discovered=2,
                urls_processed=1,
                pdfs_discovered=2,
                pdfs_parsed=1,
                pages_sent_to_llm=1,
                error_count=1,
                config_snapshot={},
                result_summary={},
            ),
        ]
    )
    db_session.flush()

    @contextmanager
    def session_context():
        yield db_session

    mocker.patch("services.api.src.project.services.get_session", side_effect=session_context)

    summary = services.get_project_analysis_summary(project.id)

    assert summary is not None
    assert summary.urls.dict() == {
        "total": 2,
        "pending": 0,
        "processing": 0,
        "done": 1,
        "failed": 1,
    }
    assert summary.pdfs.dict() == {"total": 2, "parsed": 1, "failed": 1}
    assert summary.evaluations.evaluated_pages == 1
    # SQLite drops timezone information; PostgreSQL preserves it.
    assert summary.last_crawled_at == now.replace(tzinfo=None)
    assert summary.latest_run is not None
    assert summary.latest_run.status == PipelineRunStatus.SUCCEEDED


def test_project_analysis_summary_returns_none_for_unknown_project(
    db_session,
    mocker,
) -> None:
    @contextmanager
    def session_context():
        yield db_session

    mocker.patch("services.api.src.project.services.get_session", side_effect=session_context)

    assert services.get_project_analysis_summary(uuid4()) is None


def test_project_analysis_summary_returns_zero_counts_without_analysis_data(
    db_session,
    mocker,
) -> None:
    project = Project(
        name="Empty project",
        domain="example.edu",
        base_url="https://example.edu",
        website_url="https://example.edu",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=[],
        data_sources=[],
        allowed_hosts=["example.edu"],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
    db_session.add(project)
    db_session.flush()

    @contextmanager
    def session_context():
        yield db_session

    mocker.patch("services.api.src.project.services.get_session", side_effect=session_context)

    summary = services.get_project_analysis_summary(project.id)

    assert summary is not None
    assert summary.urls.total == 0
    assert summary.pdfs.total == 0
    assert summary.evaluations.evaluated_pages == 0
    assert summary.latest_run is None
