from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

import packages.core.db.models  # noqa: F401
from packages.core.db.models.Base import Base
from packages.core.db.models.LLMContentType import LLMContentType
from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMCriterionStep import LLMCriterionStep
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.PageContentEvaluationRun import PageContentEvaluationRun
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PageAuditRun import PageAuditRun, PageAuditRunStatus
from packages.core.db.models.PageSignal import PageSignal, PageSignalStatus
from packages.core.db.models.PdfDocument import PdfDocument, PdfDocumentStatus
from packages.core.db.models.PdfDocumentSource import PdfDocumentSource
from packages.core.db.models.PdfLlmEvaluationRun import PdfLlmEvaluationRun
from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.models.LLMStepRun import LLMStepRun
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from services.api.src.reports import services


def test_report_pages_return_pending_score_without_page_level_result(mocker) -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        _create_url(session, project=project, status=URLStatus.DONE)
        session.commit()

    _patch_get_session(mocker=mocker, session_factory=session_factory)

    report = services.get_project_report_pages(project_id=str(project.id))

    assert report is not None
    assert report.project_score is None
    assert report.page_score_sum == 0
    assert report.page_score_average is None
    assert report.page_score_count == 0
    assert report.project_total_pages == 1
    assert report.status_counts.done == 1
    assert report.pages[0].score_status == "pending"
    assert report.pages[0].score is None


def test_report_pages_expose_completed_evaluations_without_aggregate_score(mocker) -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        content_type = _create_content_type(session)
        first_page = _create_url(
            session,
            project=project,
            url="https://www.thws.de/studium/",
            h1="Studium",
            status=URLStatus.DONE,
        )
        second_page = _create_url(
            session,
            project=project,
            url="https://www.thws.de/international/",
            h1="International",
            status=URLStatus.DONE,
        )
        _create_evaluation(
            session,
            project=project,
            page=first_page,
            content_type=content_type,
            final_score=80,
        )
        _create_evaluation(
            session,
            project=project,
            page=second_page,
            content_type=content_type,
            final_score=60,
        )
        session.commit()

    _patch_get_session(mocker=mocker, session_factory=session_factory)

    report = services.get_project_report_pages(project_id=str(project.id))

    assert report is not None
    assert report.score_contract_version == "independent-content-criteria-v1"
    assert report.aggregation_method == "none"
    assert report.project_score is None
    assert report.project_stars is None
    assert report.aggregate_score is None
    assert report.status_counts.scored == 2
    assert report.page_score_sum == 140
    assert report.page_score_average == 70
    assert report.page_score_count == 2
    assert report.project_total_pages == 2
    assert {page.url: page.score for page in report.pages} == {
        first_page.url: 80,
        second_page.url: 60,
    }
    assert {page.url: page.stars for page in report.pages} == {
        first_page.url: 4,
        second_page.url: 3,
    }
    assert {page.score_status for page in report.pages} == {"completed"}
    assert report.pages[1].summary == "Useful page summary."
    assert report.pages[1].gaps == ["Add more international details."]


def test_scored_pages_uses_only_latest_evaluation_per_page(mocker) -> None:
    session_factory = _build_session_factory()
    baseline = datetime(2026, 6, 24, tzinfo=timezone.utc)

    with session_factory() as session:
        project = _create_project(session)
        content_type = _create_content_type(session)
        first_page = _create_url(
            session,
            project=project,
            url="https://www.thws.de/studium/",
        )
        second_page = _create_url(
            session,
            project=project,
            url="https://www.thws.de/international/",
        )
        _create_evaluation(
            session,
            project=project,
            page=first_page,
            content_type=content_type,
            final_score=10,
            started_at=baseline,
        )
        _create_evaluation(
            session,
            project=project,
            page=first_page,
            content_type=content_type,
            final_score=90,
            started_at=baseline + timedelta(hours=2),
        )
        _create_evaluation(
            session,
            project=project,
            page=second_page,
            content_type=content_type,
            final_score=50,
            started_at=baseline + timedelta(hours=1),
        )
        session.commit()

    _patch_get_session(mocker=mocker, session_factory=session_factory)

    report = services.get_project_report_pages(project_id=str(project.id))

    assert report is not None
    assert report.project_score is None
    assert report.scored_pages == 2
    assert report.page_score_sum == 140
    assert report.page_score_average == 70
    assert report.page_score_count == 2
    assert {page.url: page.score for page in report.pages} == {
        first_page.url: 90,
        second_page.url: 50,
    }


def test_latest_failed_evaluation_does_not_fall_back_to_stale_score(mocker) -> None:
    session_factory = _build_session_factory()
    baseline = datetime(2026, 6, 24, tzinfo=timezone.utc)

    with session_factory() as session:
        project = _create_project(session)
        content_type = _create_content_type(session)
        page = _create_url(session, project=project)
        _create_evaluation(
            session,
            project=project,
            page=page,
            content_type=content_type,
            final_score=80,
            started_at=baseline,
        )
        _create_evaluation(
            session,
            project=project,
            page=page,
            content_type=content_type,
            final_score=None,
            status="failed",
            started_at=baseline + timedelta(hours=1),
        )
        session.commit()

    _patch_get_session(mocker=mocker, session_factory=session_factory)

    report = services.get_project_report_pages(project_id=str(project.id))

    assert report is not None
    assert report.project_score is None
    assert report.scored_pages == 0
    assert report.page_score_sum == 0
    assert report.page_score_average is None
    assert report.page_score_count == 0
    assert report.pages[0].score is None
    assert report.pages[0].score_status == "failed"


def test_partial_evaluation_is_not_reported_as_completed(mocker) -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        content_type = _create_content_type(session)
        page = _create_url(session, project=project)
        _create_evaluation(
            session,
            project=project,
            page=page,
            content_type=content_type,
            final_score=50,
            status="partial",
        )
        session.commit()

    _patch_get_session(mocker=mocker, session_factory=session_factory)

    report = services.get_project_report_pages(project_id=str(project.id))

    assert report is not None
    assert report.project_score is None
    assert report.scored_pages == 1
    assert report.page_score_sum == 50
    assert report.page_score_average == 50
    assert report.page_score_count == 1
    assert report.pages[0].score == 50
    assert report.pages[0].score_status == "partial"


def test_report_page_detail_returns_page_content_steps_and_actions(mocker) -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project, text_content="Page excerpt")
        content_type = _create_content_type(session)
        criterion = _create_criterion(session)
        step = _create_step(session, criterion=criterion)
        evaluation = _create_evaluation(
            session=session,
            project=project,
            page=page,
            content_type=content_type,
            final_score=75,
        )
        _create_step_result(
            session=session,
            project=project,
            page=page,
            evaluation=evaluation,
            content_type=content_type,
            criterion=criterion,
            step=step,
            score=6,
            score_max=8,
        )
        session.commit()

    _patch_get_session(mocker=mocker, session_factory=session_factory)

    detail = services.get_project_report_page_detail(
        project_id=str(project.id),
        page_id=str(page.id),
    )

    assert detail is not None
    assert detail.content_preview == "Page excerpt"
    assert detail.content_type == "Studiengangsbeschreibung"
    assert detail.provider == "gemini"
    assert detail.model == "gemini-test"
    assert detail.criteria[0].criterion_code == "logical_correctness"
    assert detail.criteria[0].normalized_score == 75
    assert detail.steps[0].raw_response == "TOTAL SCORE: 6 / 8"
    assert detail.recommended_actions == ["Add more international details."]
    assert detail.source_pipeline_run_id is None


def test_report_api_exposes_html_pdf_group_page_and_project_layers(mocker) -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project, text_content="Application overview")
        content_type = _create_content_type(session)
        html_evaluation = _create_evaluation(
            session=session,
            project=project,
            page=page,
            content_type=content_type,
            final_score=70,
        )
        document = PdfDocument(
            project_id=project.id,
            pdf_url="https://www.thws.de/application.pdf",
            status=PdfDocumentStatus.PARSED,
        )
        session.add(document)
        session.flush()
        session.add(
            PdfDocumentSource(
                pdf_document_id=document.id,
                source_page_id=page.id,
                first_seen_at=datetime.now(timezone.utc),
                last_seen_at=datetime.now(timezone.utc),
            )
        )
        pdf_snapshot = PdfContentSnapshot(
            pdf_document_id=document.id,
            content_hash="b" * 64,
            title="Application guide",
            file_name="application.pdf",
            markdown_content="# Application",
            text_content="Application details",
            final_url=document.pdf_url,
            extractor_version="test+normalize-v1",
            is_complete=True,
            fetched_at=datetime.now(timezone.utc),
        )
        session.add(pdf_snapshot)
        session.flush()
        pdf_evaluation = PdfLlmEvaluationRun(
            project_id=project.id,
            pdf_document_id=document.id,
            pdf_content_snapshot_id=pdf_snapshot.id,
            status="completed",
            provider="gemini",
            model="gemini-test",
            chunk_prompt_template="chunk",
            aggregation_prompt_template="aggregate",
            aggregation_status="completed",
            final_score=82,
            executive_summary="Detailed application guide.",
            gaps=["No update date"],
            recommendations=[{"priority": "high", "recommendation": "Add update date"}],
            result_payload={
                "strongest_topics": ["Required documents"],
                "extraction_quality_issues": ["One complex table"],
            },
            started_at=datetime.now(timezone.utc),
            finished_at=datetime.now(timezone.utc),
            input_tokens=100,
            output_tokens=50,
            total_tokens=150,
            estimated_cost=Decimal("0.01"),
            cost_currency="USD",
        )
        session.add(pdf_evaluation)
        session.flush()
        page_aggregate = PageContentEvaluationRun(
            project_id=project.id,
            url_id=page.id,
            pipeline_run_id=uuid4(),
            html_evaluation_run_id=html_evaluation.id,
            pdf_evaluation_run_ids=[str(pdf_evaluation.id)],
            input_hash="c" * 64,
            status="completed",
            provider="gemini",
            model="gemini-test",
            prompt_template="page aggregate",
            result_payload={
                "pdf_overview": {
                    "status": "completed",
                    "pdf_count": 1,
                    "completed_count": 1,
                    "overall_score": 80,
                    "summary": "The PDF adds application details.",
                    "strengths": ["Detailed documents"],
                    "gaps": ["Update date missing"],
                    "recommendations": [],
                },
                "combined_page_evaluation": {
                    "overall_score": 78,
                    "summary": "HTML and PDF complement each other.",
                    "html_strengths": ["Clear overview"],
                    "html_gaps": ["Documents missing"],
                    "pdf_contributions": ["The PDF lists required documents"],
                    "cross_content_issues": ["Details require opening a PDF"],
                    "recommendations": [],
                },
                "input_completeness": {
                    "linked_pdf_count": 2,
                    "included_pdf_count": 1,
                    "unavailable_pdf_count": 1,
                    "unavailable_pdfs": [
                        {
                            "pdf_document_id": "missing-pdf",
                            "url": "https://www.thws.de/missing.pdf",
                            "status": "failed",
                            "reason": "PDF parsing failed",
                        }
                    ],
                },
            },
            final_score=78,
            summary="HTML and PDF complement each other.",
            gaps=[],
            recommendations=[],
            started_at=datetime.now(timezone.utc),
            finished_at=datetime.now(timezone.utc),
        )
        session.add(page_aggregate)
        session.flush()
        source_pipeline_run_id = page_aggregate.pipeline_run_id
        session.add(
            ProjectContentEvaluationRun(
                project_id=project.id,
                page_evaluation_run_ids=[str(page_aggregate.id)],
                input_hash="d" * 64,
                status="completed",
                provider="gemini",
                model="gemini-test",
                prompt_template="project aggregate",
                result_payload={
                    "overall_score": 76,
                    "summary": "Project summary",
                    "strongest_topics": ["Admissions"],
                    "recurring_gaps": ["PDF-only details"],
                    "prioritized_recommendations": [],
                    "input_completeness": {
                        "requested_page_count": 2,
                        "included_page_count": 1,
                        "unavailable_page_count": 1,
                        "unavailable_pages": [
                            {
                                "evaluation_run_id": "missing-page",
                                "status": "failed",
                                "reason": "HTML evaluation failed",
                            }
                        ],
                    },
                },
                final_score=76,
                summary="Project summary",
                gaps=["PDF-only details"],
                recommendations=[],
                started_at=datetime.now(timezone.utc),
                finished_at=datetime.now(timezone.utc),
            )
        )
        session.commit()

    _patch_get_session(mocker=mocker, session_factory=session_factory)

    report = services.get_project_report_pages(project_id=str(project.id))
    detail = services.get_project_report_page_detail(
        project_id=str(project.id),
        page_id=str(page.id),
    )
    pdf_library = services.get_project_pdf_documents(project_id=str(project.id))
    pdf_detail = services.get_project_pdf_document_detail(
        project_id=str(project.id),
        pdf_document_id=str(document.id),
    )

    assert report is not None
    assert report.project_content_evaluation is not None
    assert report.project_content_evaluation.score == 76
    assert report.project_content_evaluation.unavailable_page_count == 1
    assert report.project_content_evaluation.unavailable_pages[0].reason == "HTML evaluation failed"
    assert report.pages[0].pdf_overview is not None
    assert report.pages[0].pdf_overview.overall_score == 80
    assert detail is not None
    assert detail.html_evaluation is not None
    assert detail.linked_pdf_evaluations[0].score == 82
    assert detail.page_content_evaluation is not None
    assert detail.source_pipeline_run_id == str(source_pipeline_run_id)
    assert detail.page_content_evaluation.pdf_contributions == [
        "The PDF lists required documents"
    ]
    assert detail.page_content_evaluation.unavailable_pdf_count == 1
    assert detail.page_content_evaluation.unavailable_pdfs[0].reason == "PDF parsing failed"
    assert pdf_library is not None
    assert pdf_library.total == 1
    assert pdf_library.documents[0].source_page_count == 1
    assert pdf_library.documents[0].score == 82
    assert pdf_detail is not None
    assert pdf_detail.source_pages[0].page_id == str(page.id)
    assert pdf_detail.evaluation is not None
    assert pdf_detail.evaluation.score == 82


def test_report_page_detail_survives_a_step_result_without_a_raw_response(mocker) -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project)
        content_type = _create_content_type(session)
        criterion = _create_criterion(session)
        step = _create_step(session, criterion=criterion)
        evaluation = _create_evaluation(
            session=session,
            project=project,
            page=page,
            content_type=content_type,
            final_score=50,
        )
        _create_step_result(
            session=session,
            project=project,
            page=page,
            evaluation=evaluation,
            content_type=content_type,
            criterion=criterion,
            step=step,
            score=4,
            score_max=8,
            raw_response=None,
        )
        session.commit()

    _patch_get_session(mocker=mocker, session_factory=session_factory)

    detail = services.get_project_report_page_detail(
        project_id=str(project.id),
        page_id=str(page.id),
    )

    assert detail is not None
    assert detail.steps[0].raw_response is None


def test_report_page_detail_returns_the_latest_page_audit(mocker) -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project, text_content="Study program")
        snapshot = session.scalar(
            select(URLContentSnapshot).where(URLContentSnapshot.url_id == page.id)
        )
        assert snapshot is not None
        audit_run = PageAuditRun(
            url_id=page.id,
            url_content_snapshot_id=snapshot.id,
            status=PageAuditRunStatus.COMPLETED,
            audit_version="page-audit-v1",
            declared_language="de",
            detected_language="de",
            language_confidence=0.9,
            completed_at=datetime(2026, 8, 27, tzinfo=timezone.utc),
        )
        session.add(audit_run)
        session.flush()
        session.add(
            PageSignal(
                audit_run_id=audit_run.id,
                signal_key="language.hreflang",
                instance_key="default",
                status=PageSignalStatus.MISSING,
                detector="hreflang_reciprocity",
                detector_version="1.0.0",
                confidence=1.0,
                details={"reason": "no_hreflang_alternates"},
                fingerprint="a" * 64,
            )
        )
        session.add(
            PageSignal(
                audit_run_id=audit_run.id,
                signal_key="language.metadata",
                instance_key="default",
                status=PageSignalStatus.VALID,
                detector="language_metadata",
                detector_version="1.0.0",
                confidence=1.0,
                evidence_excerpt="de",
                details={},
                fingerprint="b" * 64,
            )
        )
        session.commit()

    _patch_get_session(mocker=mocker, session_factory=session_factory)

    detail = services.get_project_report_page_detail(
        project_id=str(project.id),
        page_id=str(page.id),
    )

    assert detail is not None
    assert detail.page_audit is not None
    assert detail.page_audit.declared_language == "de"
    assert detail.page_audit.valid_count == 1
    assert detail.page_audit.missing_count == 1
    assert [signal.signal_key for signal in detail.page_audit.signals] == [
        "language.hreflang",
        "language.metadata",
    ]


def test_report_page_detail_has_no_audit_before_the_audit_stage_runs(mocker) -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project)
        session.commit()

    _patch_get_session(mocker=mocker, session_factory=session_factory)

    detail = services.get_project_report_page_detail(
        project_id=str(project.id),
        page_id=str(page.id),
    )

    assert detail is not None
    assert detail.page_audit is None


def test_report_page_detail_returns_none_for_unknown_project(mocker) -> None:
    session_factory = _build_session_factory()
    _patch_get_session(mocker=mocker, session_factory=session_factory)

    detail = services.get_project_report_page_detail(
        project_id=str(uuid4()),
        page_id=str(uuid4()),
    )

    assert detail is None


def test_workspace_overview_aggregates_projects_without_project_scoped_calls(mocker) -> None:
    session_factory = _build_session_factory()
    baseline = datetime(2026, 7, 1, tzinfo=timezone.utc)

    with session_factory() as session:
        first = _create_project(session)
        second = _create_project(session)
        second.domain = "www.example.edu"
        second.base_url = "https://www.example.edu"
        second.website_url = "https://www.example.edu"
        first_page = _create_url(session, project=first)
        _create_url(session, project=second, url="https://www.example.edu/", status=URLStatus.FAILED)
        session.flush()
        session.add_all([
            ProjectContentEvaluationRun(
                project_id=first.id, page_evaluation_run_ids=[str(first_page.id)],
                input_hash="e" * 64, status="completed", provider="gemini", model="test",
                prompt_template="aggregate", result_payload={}, final_score=72,
                started_at=baseline, finished_at=baseline + timedelta(minutes=10),
            ),
            ProjectContentEvaluationRun(
                project_id=second.id, page_evaluation_run_ids=[],
                input_hash="f" * 64, status="completed", provider="gemini", model="test",
                prompt_template="aggregate", result_payload={}, final_score=45,
                started_at=baseline, finished_at=baseline + timedelta(minutes=20),
            ),
        ])
        session.commit()

    _patch_get_session(mocker=mocker, session_factory=session_factory)

    overview = services.get_workspace_overview()

    assert overview.project_count == 2
    assert overview.portfolio_score == 58.5
    assert [project.score for project in overview.projects] == [72, 45]
    assert overview.projects[0].urls_done == 1
    assert overview.projects[1].urls_failed == 1
    assert overview.scored_pages == 1


def _build_session_factory():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def _patch_get_session(mocker, session_factory) -> None:
    @contextmanager
    def fake_get_session():
        with session_factory() as session:
            yield session

    mocker.patch("services.api.src.reports.services.get_session", fake_get_session)


def _create_project(session: Session) -> Project:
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
    session.add(project)
    return project


def _create_url(
    session: Session,
    project: Project,
    url: str = "https://www.thws.de/",
    h1: str = "THWS",
    text_content: str = "",
    status: URLStatus = URLStatus.DONE,
) -> URL:
    page = URL(
        id=uuid4(),
        project_id=project.id,
        url=url,
        status=status,
        last_crawled=datetime(2026, 6, 24, tzinfo=timezone.utc),
    )
    session.add(page)
    session.add(
        URLContentSnapshot(
            id=uuid4(),
            url_id=page.id,
            raw_html=f"<h1>{h1}</h1><p>{text_content}</p>",
            text_content=text_content,
            h1=h1,
            title=h1,
            source_hash=str(uuid4()).replace("-", ""),
            final_url=url,
            status_code=200,
            content_type="text/html",
            content_length=len(text_content),
            extractor_version="test",
            is_complete=True,
            fetched_at=page.last_crawled,
        )
    )
    return page


def _page_text_content(session: Session, page: URL) -> str:
    snapshot = session.scalar(select(URLContentSnapshot).where(URLContentSnapshot.url_id == page.id))
    assert snapshot is not None
    return snapshot.text_content or ""


def _create_content_type(session: Session) -> LLMContentType:
    content_type = LLMContentType(
        id=uuid4(),
        code="program_description",
        name="Studiengangsbeschreibung",
        description="Program page",
        sort_order=1,
        is_active=True,
    )
    session.add(content_type)
    return content_type


def _create_criterion(session: Session) -> LLMCriterion:
    criterion = LLMCriterion(
        id=uuid4(),
        code="logical_correctness",
        name="Logical Correctness",
        description="Logic",
        sort_order=1,
        weight=1,
        is_active=True,
    )
    session.add(criterion)
    return criterion


def _create_step(session: Session, criterion: LLMCriterion) -> LLMCriterionStep:
    step = LLMCriterionStep(
        id=uuid4(),
        criterion_id=criterion.id,
        code="scoreLogicalCorrectness",
        name="scoreLogicalCorrectness",
        description="Logic step",
        prompt_template="{{content}}",
        input_keys=["content"],
        parser_code="logical_correctness",
        depends_on_step_code=None,
        sort_order=1,
        is_active=True,
    )
    session.add(step)
    return step


def _create_evaluation(
    session: Session,
    project: Project,
    page: URL,
    content_type: LLMContentType,
    final_score: float | None,
    status: str = "completed",
    started_at: datetime | None = None,
) -> LLMPageEvaluationRun:
    evaluation_started_at = started_at or datetime(2026, 6, 24, tzinfo=timezone.utc)
    evaluation = LLMPageEvaluationRun(
        id=uuid4(),
        project_id=project.id,
        url_id=page.id,
        content_type_id=content_type.id,
        page_url=page.url,
        content_snapshot=_page_text_content(session=session, page=page),
        status=status,
        provider="gemini",
        model="gemini-test",
        trigger_source="manual",
        final_score=final_score,
        final_score_max=100,
        summary="Useful page summary.",
        gaps=["Add more international details."],
        recommendations=["Add concrete international admission facts."],
        started_at=evaluation_started_at,
        finished_at=evaluation_started_at + timedelta(hours=1),
    )
    session.add(evaluation)
    return evaluation


def _create_step_result(
    session: Session,
    project: Project,
    page: URL,
    evaluation: LLMPageEvaluationRun,
    content_type: LLMContentType,
    criterion: LLMCriterion,
    step: LLMCriterionStep,
    score: float,
    score_max: float,
    raw_response: str | None = "TOTAL SCORE: 6 / 8",
) -> LLMStepResult:
    run = LLMStepRun(
        id=uuid4(),
        page_evaluation_run_id=evaluation.id,
        project_id=project.id,
        url_id=page.id,
        content_type_id=content_type.id,
        criterion_id=criterion.id,
        step_id=step.id,
        parent_step_run_id=None,
        page_url=page.url,
        step_code=step.code,
        status="completed",
        provider="gemini",
        model="gemini-test",
        input_payload={"content": _page_text_content(session=session, page=page)},
        prompt_template="{{content}}",
        rendered_prompt=_page_text_content(session=session, page=page),
        started_at=datetime(2026, 6, 24, tzinfo=timezone.utc),
        finished_at=datetime(2026, 6, 24, 1, tzinfo=timezone.utc),
    )
    result = LLMStepResult(
        id=uuid4(),
        step_run_id=run.id,
        raw_response=raw_response,
        parsed_output={"total_score": score, "score_max": score_max},
        parse_status="parsed",
        score=score,
        score_max=score_max,
        summary="Logical flow is strong.",
        gaps=["Add more international details."],
        recommendations=["Add concrete international admission facts."],
    )
    session.add(run)
    session.add(result)
    return result
