from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.models.LLMStepRun import LLMStepRun
from packages.core.db.models.Project import Project
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.pipeline_runs import PipelineRunStatus
from services.api.src.reports.schemas import (
    HistoricalCategoryScoreDto,
    HistoricalScorePointDto,
    ProjectScoreHistoryDto,
)
from services.api.src.reports.services import get_project_score_history


def test_score_history_maps_runs_chronologically_with_missing_categories(
    db_session: Session, monkeypatch
) -> None:
    project = _project("history.example")
    other_project = _project("other.example")
    db_session.add_all([project, other_project])
    db_session.flush()

    coverage = _criterion("coverage", "Coverage", 10)
    citations = _criterion("citations", "Citation readiness", 20)
    db_session.add_all([coverage, citations])
    db_session.flush()

    first_page = _page_evaluation(project.id)
    second_page = _page_evaluation(project.id)
    other_page = _page_evaluation(other_project.id)
    db_session.add_all([first_page, second_page, other_page])
    db_session.flush()

    _score(db_session, project.id, first_page.id, coverage.id, 7, 10)
    _score(db_session, project.id, first_page.id, citations.id, 40, 100)
    _score(db_session, project.id, second_page.id, coverage.id, 9, 10)
    _score(db_session, other_project.id, other_page.id, coverage.id, 1, 10)

    later = datetime(2026, 8, 23, 14, tzinfo=timezone.utc)
    earlier = later - timedelta(days=20)
    db_session.add_all(
        [
            _aggregate(project.id, [second_page.id], 84, later),
            _aggregate(project.id, [first_page.id], 65, earlier),
            _aggregate(other_project.id, [other_page.id], 10, earlier),
            _aggregate(project.id, [first_page.id], 99, later, status="failed"),
        ]
    )
    db_session.flush()
    _use_session(monkeypatch, db_session)

    history = get_project_score_history(str(project.id))

    assert history is not None
    assert [point.overall_score for point in history.points] == [65, 84]
    assert [(item.code, item.score) for item in history.points[0].categories] == [
        ("coverage", 70.0),
        ("citations", 40.0),
    ]
    assert [(item.code, item.score) for item in history.points[1].categories] == [
        ("coverage", 90.0)
    ]


def test_score_history_returns_empty_for_project_without_completed_analysis(
    db_session: Session, monkeypatch
) -> None:
    project = _project("empty.example")
    db_session.add(project)
    db_session.flush()
    _use_session(monkeypatch, db_session)

    history = get_project_score_history(str(project.id))

    assert history == ProjectScoreHistoryDto(project_id=str(project.id), points=[])
    assert get_project_score_history(str(uuid4())) is None


def test_score_history_excludes_formal_report_pipeline_runs(
    db_session: Session, monkeypatch
) -> None:
    project = _project("report-history.example")
    db_session.add(project)
    db_session.flush()

    scored_at = datetime(2026, 8, 23, 14, tzinfo=timezone.utc)
    formal_report_at = scored_at + timedelta(days=1)
    evaluation = _aggregate(project.id, [], 78, scored_at)
    db_session.add_all(
        [
            evaluation,
            PipelineRun(
                pipeline_name="formal-report",
                project_id=project.id,
                status=PipelineRunStatus.SUCCEEDED,
                started_at=formal_report_at - timedelta(minutes=2),
                completed_at=formal_report_at,
            ),
        ]
    )
    db_session.flush()
    _use_session(monkeypatch, db_session)

    history = get_project_score_history(str(project.id))

    assert history is not None
    assert len(history.points) == 1
    assert history.points[0].overall_score == 78
    assert history.points[0].analysis_at == scored_at
    assert history.points[0].pipeline_run_id == str(evaluation.pipeline_run_id)
    assert history.points[0].categories == []
    assert [band.count for band in history.points[0].score_bands] == [0, 0, 0, 0, 0]


def test_score_history_endpoint(client: TestClient, mocker) -> None:
    project_id = uuid4()
    completed_at = datetime(2026, 8, 23, tzinfo=timezone.utc)
    history = ProjectScoreHistoryDto(
        project_id=str(project_id),
        points=[
            HistoricalScorePointDto(
                analysis_at=completed_at,
                evaluation_run_id=str(uuid4()),
                pipeline_run_id=str(uuid4()),
                overall_score=78,
                categories=[
                    HistoricalCategoryScoreDto(
                        code="coverage", name="Coverage", score=72
                    )
                ],
            )
        ],
    )
    get_history = mocker.patch(
        "services.api.src.reports.router.get_project_score_history", return_value=history
    )

    response = client.get(f"/reports/projects/{project_id}/score-history")

    assert response.status_code == 200
    assert response.json()["points"][0]["overall_score"] == 78
    get_history.assert_called_once_with(str(project_id))


def test_score_history_endpoint_returns_not_found(client: TestClient, mocker) -> None:
    mocker.patch("services.api.src.reports.router.get_project_score_history", return_value=None)
    response = client.get(f"/reports/projects/{uuid4()}/score-history")
    assert response.status_code == 404


def _project(domain: str) -> Project:
    return Project(
        name=domain,
        domain=domain,
        base_url=f"https://{domain}",
        website_url=f"https://{domain}/",
        sitemap_url="",
    )


def _criterion(code: str, name: str, sort_order: int) -> LLMCriterion:
    return LLMCriterion(
        code=code,
        name=name,
        description=name,
        required_input_keys=[],
        expected_output_schema={},
        sort_order=sort_order,
    )


def _page_evaluation(project_id: UUID) -> LLMPageEvaluationRun:
    now = datetime(2026, 8, 1, tzinfo=timezone.utc)
    return LLMPageEvaluationRun(
        project_id=project_id,
        url_id=uuid4(),
        page_url="https://example.test/page",
        content_snapshot="content",
        status="completed",
        provider="test",
        model="test",
        trigger_source="test",
        started_at=now,
        finished_at=now,
    )


def _score(
    session: Session,
    project_id: UUID,
    page_evaluation_id: UUID,
    criterion_id: UUID,
    score: float,
    score_max: float,
) -> None:
    now = datetime(2026, 8, 1, tzinfo=timezone.utc)
    run = LLMStepRun(
        project_id=project_id,
        page_evaluation_run_id=page_evaluation_id,
        criterion_id=criterion_id,
        status="completed",
        provider="test",
        mode="per_page",
        input_payload={},
        prompt_template="test",
        rendered_prompt="test",
        started_at=now,
        finished_at=now,
    )
    session.add(run)
    session.flush()
    session.add(
        LLMStepResult(
            step_run_id=run.id,
            payload={},
            parsed_output={},
            score=score,
            score_max=score_max,
            gaps=[],
            recommendations=[],
        )
    )


def _aggregate(
    project_id: UUID,
    page_ids: list[UUID],
    score: float,
    completed_at: datetime,
    *,
    status: str = "completed",
) -> ProjectContentEvaluationRun:
    return ProjectContentEvaluationRun(
        project_id=project_id,
        pipeline_run_id=uuid4(),
        page_evaluation_run_ids=[str(value) for value in page_ids],
        input_hash=uuid4().hex,
        status=status,
        provider="test",
        model="test",
        prompt_template="test",
        result_payload={},
        final_score=score,
        gaps=[],
        recommendations=[],
        started_at=completed_at - timedelta(minutes=5),
        finished_at=completed_at,
    )


def _use_session(monkeypatch, session: Session) -> None:
    @contextmanager
    def session_scope():
        yield session

    monkeypatch.setattr("services.api.src.reports.services.get_session", session_scope)
