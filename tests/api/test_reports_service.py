from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

import packages.core.db.models  # noqa: F401
from packages.core.db.models.Base import Base
from packages.core.db.models.LLMContentType import LLMContentType
from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMCriterionStep import LLMCriterionStep
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.models.LLMStepRun import LLMStepRun
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.URL import URL, URLStatus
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
    assert [page.score for page in report.pages] == [None, None]
    assert [page.stars for page in report.pages] == [None, None]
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
    assert {page.url: page.score for page in report.pages} == {
        first_page.url: None,
        second_page.url: None,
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
    assert report.pages[0].score is None
    assert report.pages[0].score_status == "partial"


def test_report_page_detail_returns_page_content_steps_and_actions(mocker) -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project, first_500_words="Page excerpt")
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
    assert detail.first_500_words == "Page excerpt"
    assert detail.content_type == "Studiengangsbeschreibung"
    assert detail.provider == "gemini"
    assert detail.model == "gemini-test"
    assert detail.criteria[0].criterion_code == "logical_correctness"
    assert detail.criteria[0].normalized_score == 75
    assert detail.steps[0].raw_response == "TOTAL SCORE: 6 / 8"
    assert detail.recommended_actions == ["Add more international details."]


def test_report_page_detail_returns_none_for_unknown_project(mocker) -> None:
    session_factory = _build_session_factory()
    _patch_get_session(mocker=mocker, session_factory=session_factory)

    detail = services.get_project_report_page_detail(
        project_id=str(uuid4()),
        page_id=str(uuid4()),
    )

    assert detail is None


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
    first_500_words: str = "",
    status: URLStatus = URLStatus.DONE,
) -> URL:
    page = URL(
        id=uuid4(),
        project_id=project.id,
        url=url,
        h1=h1,
        first_500_words=first_500_words,
        status=status,
        last_crawled=datetime(2026, 6, 24, tzinfo=timezone.utc),
    )
    session.add(page)
    return page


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
        content_snapshot=page.first_500_words or "",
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
        input_payload={"content": page.first_500_words},
        prompt_template="{{content}}",
        rendered_prompt=page.first_500_words or "",
        started_at=datetime(2026, 6, 24, tzinfo=timezone.utc),
        finished_at=datetime(2026, 6, 24, 1, tzinfo=timezone.utc),
    )
    result = LLMStepResult(
        id=uuid4(),
        step_run_id=run.id,
        raw_response="TOTAL SCORE: 6 / 8",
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
