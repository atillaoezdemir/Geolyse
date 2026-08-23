from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
from uuid import uuid4

import pytest

from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.RecommendationTask import (
    RecommendationPriority,
    RecommendationStatus,
    RecommendationTask,
)
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from packages.core.pipeline_runs import PipelineRunStatus
from services.api.src.pipelines.schemas import PipelineRunTriggerResponseDto
from services.api.src.tasks.schemas import (
    PageTaskFilter,
    PageWorkflowStatus,
    RecommendationTaskUpdateDto,
)
from services.api.src.tasks.services import (
    RecommendationNotFoundError,
    get_project_tasks,
    trigger_page_analysis,
    update_recommendation_task,
)


def test_project_task_list_includes_unanalyzed_pages_and_work_summary(db_session, mocker) -> None:
    project, analyzed_page, pending_page = _stored_project_pages(db_session)
    evaluation = _evaluation(project.id, analyzed_page.id)
    db_session.add(evaluation)
    db_session.flush()
    db_session.add_all(
        [
            RecommendationTask(
                project_id=project.id,
                url_id=analyzed_page.id,
                evaluation_run_id=evaluation.id,
                source_fingerprint="a" * 64,
                description="Add deadlines",
                priority=RecommendationPriority.HIGH,
                status=RecommendationStatus.OPEN,
            ),
            RecommendationTask(
                project_id=project.id,
                url_id=analyzed_page.id,
                evaluation_run_id=evaluation.id,
                source_fingerprint="b" * 64,
                description="Add contact data",
                priority=RecommendationPriority.MEDIUM,
                status=RecommendationStatus.DONE,
            ),
        ]
    )
    db_session.flush()
    _mock_session(mocker, db_session)

    result = get_project_tasks(project.id)

    assert result.summary.total_pages == 2
    assert result.summary.pages_requiring_action == 1
    assert result.summary.open_recommendations == 1
    assert result.summary.high_priority_recommendations == 1
    by_id = {page.page_id: page for page in result.pages}
    assert by_id[analyzed_page.id].workflow_status == PageWorkflowStatus.NEEDS_ATTENTION
    assert by_id[analyzed_page.id].highest_priority == RecommendationPriority.HIGH
    assert by_id[pending_page.id].workflow_status == PageWorkflowStatus.NOT_ANALYZED
    assert by_id[pending_page.id].highest_priority is None

    filtered = get_project_tasks(project.id, task_filter=PageTaskFilter.NEEDS_ATTENTION)
    assert [page.page_id for page in filtered.pages] == [analyzed_page.id]


def test_update_recommendation_done_dismissed_and_reopened(db_session, mocker) -> None:
    project, page, _ = _stored_project_pages(db_session)
    task = RecommendationTask(
        project_id=project.id,
        url_id=page.id,
        source_fingerprint="c" * 64,
        description="Add an FAQ",
    )
    db_session.add(task)
    db_session.flush()
    _mock_session(mocker, db_session)

    done = update_recommendation_task(
        project.id,
        task.id,
        RecommendationTaskUpdateDto(
            status=RecommendationStatus.DONE,
            priority=RecommendationPriority.HIGH,
        ),
    )
    assert done.completed_at is not None
    assert done.priority == RecommendationPriority.HIGH

    dismissed = update_recommendation_task(
        project.id,
        task.id,
        RecommendationTaskUpdateDto(
            status=RecommendationStatus.DISMISSED,
            dismissal_reason="University policy",
        ),
    )
    assert dismissed.dismissal_reason == "University policy"
    assert dismissed.completed_at is None

    reopened = update_recommendation_task(
        project.id,
        task.id,
        RecommendationTaskUpdateDto(status=RecommendationStatus.OPEN),
    )
    assert reopened.completed_at is None
    assert reopened.dismissed_at is None
    assert reopened.dismissal_reason is None


def test_recommendation_update_is_project_scoped(db_session, mocker) -> None:
    project, page, _ = _stored_project_pages(db_session)
    task = RecommendationTask(
        project_id=project.id,
        url_id=page.id,
        source_fingerprint="d" * 64,
        description="Add evidence",
    )
    db_session.add(task)
    db_session.flush()
    _mock_session(mocker, db_session)

    with pytest.raises(RecommendationNotFoundError):
        update_recommendation_task(
            uuid4(),
            task.id,
            RecommendationTaskUpdateDto(status=RecommendationStatus.DONE),
        )


def test_trigger_page_analysis_reuses_canonical_project_pipeline(db_session, mocker) -> None:
    project, page, _ = _stored_project_pages(db_session)
    _mock_session(mocker, db_session)
    trigger = mocker.Mock(
        return_value=PipelineRunTriggerResponseDto(
            id=str(uuid4()),
            pipeline="project-analysis",
            status=PipelineRunStatus.QUEUED,
            prefect_flow_run_id="prefect-run",
        )
    )

    result = trigger_page_analysis(project.id, page.id, trigger=trigger)

    assert result.status == PipelineRunStatus.QUEUED
    request = trigger.call_args.args[1]
    assert request.llm_only is True
    assert request.url_ids == [page.id]
    assert request.force_ai is True


def _stored_project_pages(db_session):
    project = Project(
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
    db_session.add(project)
    db_session.flush()
    now = datetime.now(timezone.utc)
    analyzed_page = URL(
        project_id=project.id,
        url="https://www.thws.de/studium/",
        status=URLStatus.DONE,
        last_crawled=now,
    )
    pending_page = URL(
        project_id=project.id,
        url="https://www.thws.de/kontakt/",
        status=URLStatus.DONE,
    )
    db_session.add_all([analyzed_page, pending_page])
    db_session.flush()
    db_session.add_all(
        [
            _snapshot(analyzed_page.id, "Study", "Study content", now),
            _snapshot(pending_page.id, "Contact", "Contact content", now),
        ]
    )
    db_session.flush()
    return project, analyzed_page, pending_page


def _snapshot(url_id, h1: str, text_content: str, fetched_at: datetime) -> URLContentSnapshot:
    return URLContentSnapshot(
        url_id=url_id,
        raw_html=f"<h1>{h1}</h1>",
        text_content=text_content,
        h1=h1,
        title=h1,
        source_hash=uuid4().hex,
        final_url=None,
        status_code=200,
        content_type="text/html",
        content_length=len(text_content),
        extractor_version="test",
        is_complete=True,
        fetched_at=fetched_at,
    )


def _evaluation(project_id, page_id) -> LLMPageEvaluationRun:
    now = datetime.now(timezone.utc)
    return LLMPageEvaluationRun(
        project_id=project_id,
        url_id=page_id,
        page_url="https://www.thws.de/studium/",
        content_snapshot="Study content",
        status="completed",
        provider="test",
        model="test",
        trigger_source="test",
        gaps=[],
        recommendations=[],
        started_at=now,
        finished_at=now,
    )


def _mock_session(mocker, db_session) -> None:
    @contextmanager
    def session_context():
        yield db_session

    mocker.patch("services.api.src.tasks.services.get_session", side_effect=session_context)
