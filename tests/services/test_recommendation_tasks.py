from __future__ import annotations

from datetime import datetime, timezone

from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.RecommendationTask import RecommendationStatus
from packages.core.db.models.URL import URL, URLStatus
from packages.core.recommendations import sync_evaluation_recommendations


def test_sync_evaluation_recommendations_is_idempotent_and_preserves_decisions(
    db_session,
) -> None:
    project = _project()
    db_session.add(project)
    db_session.flush()
    page = _page(project.id)
    db_session.add(page)
    db_session.flush()
    first = _evaluation(project.id, page.id, ["Add a concise deadline section."])
    db_session.add(first)
    db_session.flush()

    tasks = sync_evaluation_recommendations(db_session, first)
    tasks[0].status = RecommendationStatus.DONE
    db_session.flush()

    second = _evaluation(project.id, page.id, ["  Add a concise deadline section.  "])
    db_session.add(second)
    db_session.flush()
    synced = sync_evaluation_recommendations(db_session, second)

    assert len(synced) == 1
    assert synced[0].id == tasks[0].id
    assert synced[0].status == RecommendationStatus.DONE
    assert synced[0].evaluation_run_id == second.id


def test_sync_marks_recommendations_missing_from_latest_analysis_as_historical(
    db_session,
) -> None:
    project = _project()
    db_session.add(project)
    db_session.flush()
    page = _page(project.id)
    db_session.add(page)
    db_session.flush()
    first = _evaluation(project.id, page.id, ["Old recommendation"])
    db_session.add(first)
    db_session.flush()
    old_task = sync_evaluation_recommendations(db_session, first)[0]

    second = _evaluation(project.id, page.id, ["New recommendation"])
    db_session.add(second)
    db_session.flush()
    new_task = sync_evaluation_recommendations(db_session, second)[0]

    assert old_task.is_current is False
    assert new_task.is_current is True


def _project() -> Project:
    return Project(
        name="THWS",
        domain="www.thws.de",
        base_url="https://www.thws.de",
        website_url="https://www.thws.de",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=[],
        data_sources=[],
        allowed_hosts=["www.thws.de"],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )


def _page(project_id) -> URL:
    return URL(
        project_id=project_id,
        url="https://www.thws.de/studium/",
        status=URLStatus.DONE,
    )


def _evaluation(project_id, page_id, recommendations: list[str]) -> LLMPageEvaluationRun:
    now = datetime.now(timezone.utc)
    return LLMPageEvaluationRun(
        project_id=project_id,
        url_id=page_id,
        page_url="https://www.thws.de/studium/",
        content_snapshot="Page content",
        status="completed",
        provider="test",
        model="test",
        trigger_source="test",
        gaps=["Deadline information is hard to find."],
        recommendations=recommendations,
        started_at=now,
        finished_at=now,
    )
