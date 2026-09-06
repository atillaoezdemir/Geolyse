from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from typing import cast
from uuid import uuid4

from packages.core.db.models.AdminUser import AdminUser
from packages.core.db.models.CopilotConversation import CopilotConversation
from packages.core.db.models.CopilotPendingAction import CopilotActionStatus, CopilotPendingAction
from packages.core.db.models.BenchmarkCluster import BenchmarkCluster
from packages.core.db.models.BenchmarkClusterProject import BenchmarkClusterProject
from packages.core.db.models.FormalReport import FormalReport, FormalReportLanguage, FormalReportStatus
from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.models.LLMStepRun import LLMStepRun, LLMStepRunStatus
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfDocument import PdfDocument, PdfDocumentStatus
from packages.core.db.models.PdfLlmEvaluationRun import PdfLlmEvaluationRun
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.PageContentEvaluationRun import PageContentEvaluationRun
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.RecommendationTask import (
    RecommendationPriority,
    RecommendationStatus,
    RecommendationTask,
)
from packages.core.db.models.URL import URL, URLStatus
from packages.core.pipeline_runs import PipelineRunStatus
from services.api.src.copilot import services
from services.api.src.benchmarks import services as benchmark_services
from services.api.src.copilot.schemas import CopilotPageContextDto
from services.api.src.project import services as project_services
from services.api.src.copilot.resolvers import resolve_project_details
from services.api.src.copilot.screen_resolvers import resolve_screen_data


@contextmanager
def _session_context(session):
    yield session


def test_create_and_delete_conversation(db_session, mocker) -> None:
    admin = AdminUser(id=uuid4(), username="copilot-admin", password_hash="hash", singleton_key=1)
    db_session.add(admin)
    db_session.flush()
    mocker.patch("services.api.src.copilot.services.get_session", side_effect=lambda: _session_context(db_session))

    conversation = services.create_conversation(admin.id, None, "en")
    fetched = services.get_conversation(admin.id, conversation.id)

    assert fetched.id == conversation.id
    assert fetched.messages == []
    services.delete_conversation(admin.id, conversation.id)
    assert db_session.get(CopilotConversation, conversation.id) is None


class _UnconfiguredProvider:
    configured = False

    def select_article_ids(self, query: str, article_ids: list[str], context: str | None) -> list[str]:
        return []


def test_post_message_persists_safe_fallback_response(db_session, mocker, monkeypatch) -> None:
    admin = AdminUser(id=uuid4(), username="copilot-message-admin", password_hash="hash", singleton_key=1)
    db_session.add(admin)
    db_session.flush()
    mocker.patch("services.api.src.copilot.services.get_session", side_effect=lambda: _session_context(db_session))
    monkeypatch.setenv("COPILOT_ENABLED", "true")

    conversation = services.create_conversation(admin.id, None, "en")
    response = services.post_message(
        admin.id,
        conversation.id,
        "How do I create a new project?",
        provider=_UnconfiguredProvider(),  # type: ignore[arg-type]
    )

    assert response.role == "assistant"
    assert response.sources[0].id == "create-project"
    assert response.model is None
    conv = services.get_conversation(admin.id, conversation.id)
    assert conv.summary == "How do I create a new project?"
    assert len(conv.messages) == 2


def test_conversation_locale_is_limited_to_product_locales(db_session, mocker) -> None:
    admin = AdminUser(id=uuid4(), username="copilot-locale-admin", password_hash="hash", singleton_key=1)
    db_session.add(admin)
    db_session.flush()
    mocker.patch("services.api.src.copilot.services.get_session", side_effect=lambda: _session_context(db_session))

    assert services.create_conversation(admin.id, None, "de-DE").locale == "de"
    assert services.create_conversation(admin.id, None, "fr").locale == "en"


def test_current_screen_fallback_uses_safe_screen_context(db_session, mocker, monkeypatch) -> None:
    admin = AdminUser(id=uuid4(), username="copilot-screen-admin", password_hash="hash", singleton_key=1)
    project = Project(
        name="Current project",
        domain="example.org",
        base_url="https://example.org",
        website_url="https://example.org",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=[],
        data_sources=[],
        allowed_hosts=["example.org"],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
    db_session.add_all([admin, project])
    db_session.flush()
    mocker.patch("services.api.src.copilot.services.get_session", side_effect=lambda: _session_context(db_session))
    monkeypatch.setenv("COPILOT_ENABLED", "true")

    conversation = services.create_conversation(admin.id, project.id, "en")
    response = services.post_message(
        admin.id,
        conversation.id,
        "Which page am I on?",
        provider=_UnconfiguredProvider(),  # type: ignore[arg-type]
        page_context=CopilotPageContextDto(
            screen_type="reports",
            screen_title="Forged title",
            project_name="Forged project",
        ),
    )

    assert response.content == "You are currently on **Reports** for project Current project."


def test_invalid_screen_context_falls_back_to_general_without_exposing_input() -> None:
    context = services._normalize_page_context(
        CopilotPageContextDto(
            screen_type="unknown_admin_screen",
            screen_title="Untrusted title",
            screen_param="not-a-uuid",
            project_name="Untrusted project",
        ),
        "de",
    )

    assert context == {"screen_type": "general", "screen_title": "Allgemeine GEOlyse-Hilfe"}


def test_dashboard_customization_returns_explanation_and_safe_navigation(
    db_session, mocker, monkeypatch
) -> None:
    admin = AdminUser(id=uuid4(), username="copilot-dashboard-admin", password_hash="hash", singleton_key=1)
    db_session.add(admin)
    db_session.flush()
    mocker.patch("services.api.src.copilot.services.get_session", side_effect=lambda: _session_context(db_session))
    monkeypatch.setenv("COPILOT_ENABLED", "true")

    conversation = services.create_conversation(admin.id, None, "de")
    response = services.post_message(
        admin.id,
        conversation.id,
        "Dashboard anpassen",
        provider=_UnconfiguredProvider(),  # type: ignore[arg-type]
        page_context=CopilotPageContextDto(screen_type="dashboard"),
    )

    assert "Widgets" in response.content
    assert response.actions == [
        {
            "id": "open_dashboard_customizer",
            "label": "Dashboard anpassen",
            "href": "/de/dashboard?customize=1",
        }
    ]


def test_dashboard_highest_score_uses_live_workspace_leaderboard(
    db_session, mocker, monkeypatch
) -> None:
    admin = AdminUser(id=uuid4(), username="copilot-ranking-admin", password_hash="hash", singleton_key=1)
    projects = [
        Project(
            name=name,
            domain=domain,
            base_url=f"https://{domain}",
            website_url=f"https://{domain}",
            sitemap_url="",
            status=ProjectStatus.ACTIVE,
            keywords=[],
            data_sources=[],
            allowed_hosts=[domain],
            include_path_prefixes=["/"],
            exclude_path_prefixes=[],
        )
        for name, domain in (("Highest Project", "highest.example.org"), ("Lower Project", "lower.example.org"))
    ]
    db_session.add_all([admin, *projects])
    db_session.flush()
    now = datetime.now(timezone.utc)
    db_session.add_all(
        [
            ProjectContentEvaluationRun(
                project_id=projects[0].id,
                input_hash="score-high",
                status="completed",
                provider="test",
                model="test",
                prompt_template="test",
                final_score=91.5,
                started_at=now,
                finished_at=now,
            ),
            ProjectContentEvaluationRun(
                project_id=projects[1].id,
                input_hash="score-low",
                status="completed",
                provider="test",
                model="test",
                prompt_template="test",
                final_score=72.0,
                started_at=now,
                finished_at=now,
            ),
        ]
    )
    db_session.flush()
    mocker.patch("services.api.src.copilot.services.get_session", side_effect=lambda: _session_context(db_session))
    monkeypatch.setenv("COPILOT_ENABLED", "true")

    conversation = services.create_conversation(admin.id, None, "en")
    response = services.post_message(
        admin.id,
        conversation.id,
        "Which page has the highest score here?",
        provider=_UnconfiguredProvider(),  # type: ignore[arg-type]
        page_context=CopilotPageContextDto(screen_type="dashboard"),
    )

    assert response.content == "On the current dashboard, **Highest Project** currently has the highest GEO score: **91.5**."
    assert response.actions[-1].href == f"/en/projects/{projects[0].id}/overview"


def test_project_highest_score_uses_current_evaluation_pages(db_session, mocker, monkeypatch) -> None:
    admin = AdminUser(id=uuid4(), username="copilot-page-ranking-admin", password_hash="hash", singleton_key=1)
    project = Project(
        name="Scored Project",
        domain="scored.example.org",
        base_url="https://scored.example.org",
        website_url="https://scored.example.org",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=[],
        data_sources=[],
        allowed_hosts=["scored.example.org"],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
    db_session.add_all([admin, project])
    db_session.flush()
    high_url = URL(project_id=project.id, url="https://scored.example.org/high", status=URLStatus.DONE)
    low_url = URL(project_id=project.id, url="https://scored.example.org/low", status=URLStatus.DONE)
    db_session.add_all([high_url, low_url])
    db_session.flush()
    now = datetime.now(timezone.utc)
    high_run = PageContentEvaluationRun(
        project_id=project.id, url_id=high_url.id, input_hash="page-high", status="completed",
        provider="test", model="test", prompt_template="test", final_score=88.0, started_at=now,
    )
    low_run = PageContentEvaluationRun(
        project_id=project.id, url_id=low_url.id, input_hash="page-low", status="completed",
        provider="test", model="test", prompt_template="test", final_score=61.0, started_at=now,
    )
    db_session.add_all([high_run, low_run])
    db_session.flush()
    db_session.add(
        ProjectContentEvaluationRun(
            project_id=project.id,
            page_evaluation_run_ids=[str(high_run.id), str(low_run.id)],
            input_hash="project-score",
            status="completed",
            provider="test",
            model="test",
            prompt_template="test",
            final_score=75.0,
            started_at=now,
            finished_at=now,
        )
    )
    db_session.flush()
    mocker.patch("services.api.src.copilot.services.get_session", side_effect=lambda: _session_context(db_session))
    monkeypatch.setenv("COPILOT_ENABLED", "true")

    conversation = services.create_conversation(admin.id, project.id, "en")
    response = services.post_message(
        admin.id,
        conversation.id,
        "Which page has the highest score?",
        provider=_UnconfiguredProvider(),  # type: ignore[arg-type]
        page_context=CopilotPageContextDto(screen_type="research_overview"),
    )

    assert "https://scored.example.org/high" in response.content
    assert "**88.0**" in response.content
    assert response.actions[-1].href == f"/en/projects/{project.id}/research/pages/{high_url.id}"


def test_update_conversation_summary(db_session, mocker) -> None:
    admin = AdminUser(id=uuid4(), username="copilot-rename-admin", password_hash="hash", singleton_key=1)
    db_session.add(admin)
    db_session.flush()
    mocker.patch("services.api.src.copilot.services.get_session", side_effect=lambda: _session_context(db_session))

    conversation = services.create_conversation(admin.id, None, "en")
    assert conversation.summary is None

    updated = services.update_conversation_summary(admin.id, conversation.id, "Renamed Topic")
    assert updated.summary == "Renamed Topic"
    assert services.get_conversation(admin.id, conversation.id).summary == "Renamed Topic"


def test_post_message_does_not_answer_an_unknown_question_with_an_unrelated_article(
    db_session, mocker, monkeypatch
) -> None:
    admin = AdminUser(id=uuid4(), username="copilot-unknown-admin", password_hash="hash", singleton_key=1)
    db_session.add(admin)
    db_session.flush()
    mocker.patch("services.api.src.copilot.services.get_session", side_effect=lambda: _session_context(db_session))
    monkeypatch.setenv("COPILOT_ENABLED", "true")

    conversation = services.create_conversation(admin.id, None, "en")
    response = services.post_message(
        admin.id,
        conversation.id,
        "What is the capital of Mars?",
        provider=_UnconfiguredProvider(),  # type: ignore[arg-type]
    )

    assert response.sources == []
    assert response.content.startswith("I could not find a matching help topic")


def test_url_exclusion_preserves_url_and_copilot_infers_safe_action(db_session, mocker) -> None:
    project = Project(
        name="URL scope project",
        domain="example.org",
        base_url="https://example.org",
        website_url="https://example.org",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=[],
        data_sources=[],
        allowed_hosts=["example.org"],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
    db_session.add(project)
    db_session.flush()
    url = URL(project_id=project.id, url="https://example.org/about/", status=URLStatus.DONE)
    db_session.add(url)
    db_session.flush()
    mocker.patch("services.api.src.project.services.get_session", side_effect=lambda: _session_context(db_session))

    action_type, payload, _ = services._infer_action(
        db_session, project.id, "Exclude URL https://example.org/about", "en"
    )
    assert action_type == "exclude_project_url"
    assert payload["url_id"] == str(url.id)

    project_services.exclude_project_url(project.id, url.id)
    assert db_session.get(URL, url.id) is not None
    scope = project_services.get_project_url_scope(project.id)
    assert scope is not None
    assert [(rule.url, rule.rule_type.value) for rule in scope.rules] == [
        ("https://example.org/about/", "exclude")
    ]


def test_benchmark_membership_guards_primary_and_last_competitor(db_session, mocker) -> None:
    projects = [
        Project(
            name=name,
            domain=f"{name.casefold()}.example.org",
            base_url=f"https://{name.casefold()}.example.org",
            website_url=f"https://{name.casefold()}.example.org",
            sitemap_url="",
            status=ProjectStatus.ACTIVE,
            keywords=[],
            data_sources=[],
            allowed_hosts=[f"{name.casefold()}.example.org"],
            include_path_prefixes=["/"],
            exclude_path_prefixes=[],
        )
        for name in ("Primary", "CompetitorOne", "CompetitorTwo", "NewCompetitor")
    ]
    cluster = BenchmarkCluster(name="Test Cluster", discipline="informatik")
    db_session.add_all([*projects, cluster])
    db_session.flush()
    db_session.add_all(
        [
            BenchmarkClusterProject(cluster_id=cluster.id, project_id=projects[0].id, role="primary", sort_order=0),
            BenchmarkClusterProject(cluster_id=cluster.id, project_id=projects[1].id, role="competitor", sort_order=1),
            BenchmarkClusterProject(cluster_id=cluster.id, project_id=projects[2].id, role="competitor", sort_order=2),
        ]
    )
    db_session.flush()
    mocker.patch("services.api.src.benchmarks.services.get_session", side_effect=lambda: _session_context(db_session))

    added = benchmark_services.add_benchmark_member(cluster.id, projects[3].id)
    assert added.role == "competitor"
    assert benchmark_services.add_benchmark_member(cluster.id, projects[3].id).project_id == projects[3].id
    assert benchmark_services.remove_benchmark_member(cluster.id, projects[3].id) is True

    try:
        benchmark_services.remove_benchmark_member(cluster.id, projects[0].id)
    except ValueError as exc:
        assert "primary" in str(exc)
    else:
        raise AssertionError("Expected primary member removal to fail")

    assert benchmark_services.remove_benchmark_member(cluster.id, projects[2].id) is True
    try:
        benchmark_services.remove_benchmark_member(cluster.id, projects[1].id)
    except ValueError as exc:
        assert "at least one competitor" in str(exc)
    else:
        raise AssertionError("Expected last competitor removal to fail")


def test_formal_report_offer_is_returned_and_restored_in_conversation_history(
    db_session, mocker, monkeypatch
) -> None:
    admin = AdminUser(id=uuid4(), username="copilot-report-admin", password_hash="hash", singleton_key=1)
    project = Project(
        name="Report project",
        domain="example.org",
        base_url="https://example.org",
        website_url="https://example.org",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=[],
        data_sources=[],
        allowed_hosts=["example.org"],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
    db_session.add_all([admin, project])
    db_session.flush()
    db_session.add(
        PipelineRun(
            pipeline_name="project-analysis",
            project_id=project.id,
            status=PipelineRunStatus.SUCCEEDED,
            config_snapshot={},
            result_summary={},
        )
    )
    db_session.flush()
    mocker.patch("services.api.src.copilot.services.get_session", side_effect=lambda: _session_context(db_session))
    monkeypatch.setenv("COPILOT_ENABLED", "true")

    conversation = services.create_conversation(admin.id, project.id, "en")
    response = services.post_message(
        admin.id,
        conversation.id,
        "Generate an English formal report from the latest successful analysis.",
        provider=_UnconfiguredProvider(),  # type: ignore[arg-type]
    )

    assert response.pending_action is not None
    assert response.pending_action.action_type == "create_formal_report"
    assert response.pending_action.status == "offered"

    history = services.get_conversation(admin.id, conversation.id)
    assert history.messages[-1].pending_action is not None
    assert history.messages[-1].pending_action.id == response.pending_action.id


def test_expired_action_cannot_execute(db_session, mocker) -> None:
    admin = AdminUser(id=uuid4(), username="copilot-action-admin", password_hash="hash", singleton_key=1)
    db_session.add(admin)
    db_session.flush()
    mocker.patch("services.api.src.copilot.services.get_session", side_effect=lambda: _session_context(db_session))
    conversation = services.create_conversation(admin.id, None, "en")
    action = CopilotPendingAction(
        conversation_id=conversation.id,
        admin_user_id=admin.id,
        project_id=None,
        action_type="start_project_analysis",
        payload={},
        idempotency_key="copilot:test-expired",
        confirmation_token="valid-token",
        expires_at=services._now() - timedelta(seconds=1),
        status=CopilotActionStatus.OFFERED,
        result_summary={},
        created_by=admin.id,
        updated_by=admin.id,
    )
    db_session.add(action)
    db_session.flush()
    execute = mocker.patch("services.api.src.copilot.services._execute_action")

    try:
        services.confirm_action(admin.id, action.id, "valid-token")
    except services.CopilotActionError as exc:
        assert "expired" in str(exc)
    else:
        raise AssertionError("Expected expired action confirmation to fail")

    execute.assert_not_called()
    assert action.status == CopilotActionStatus.EXPIRED


def test_project_detail_resolvers_are_bounded_and_produce_scoped_links(db_session) -> None:
    project = Project(
        name="Copilot project",
        domain="example.org",
        base_url="https://example.org",
        website_url="https://example.org",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=[],
        data_sources=[],
        allowed_hosts=["example.org"],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
    other_project = Project(
        name="Other project",
        domain="other.example.org",
        base_url="https://other.example.org",
        website_url="https://other.example.org",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=[],
        data_sources=[],
        allowed_hosts=["other.example.org"],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
    db_session.add_all([project, other_project])
    db_session.flush()
    page = URL(project_id=project.id, url="https://example.org/about", status=URLStatus.DONE)
    other_page = URL(project_id=other_project.id, url="https://other.example.org/secret", status=URLStatus.DONE)
    pdf = PdfDocument(
        project_id=project.id,
        pdf_url="https://example.org/report.pdf",
        status=PdfDocumentStatus.PARSED,
    )
    db_session.add_all([page, other_page, pdf])
    db_session.flush()

    details, actions = resolve_project_details(
        db_session,
        project_id=project.id,
        query="Show page and PDF findings",
        locale="en",
    )

    assert set(details) == {"pages", "pdfs"}
    pages = cast(list[dict[str, object]], details["pages"])
    pdfs = cast(list[dict[str, object]], details["pdfs"])
    assert pages[0]["page_id"] == str(page.id)
    assert len(pages) <= 5
    assert len(pdfs) <= 5
    assert {action["id"] for action in actions} == {f"open_page:{page.id}", f"open_pdf:{pdf.id}"}
    assert all(str(other_project.id) not in action["href"] for action in actions)


def test_reports_and_history_screen_data_are_bounded_and_sanitize_failure(db_session) -> None:
    project = _screen_project("Screen data project", "screen-data.example.org")
    db_session.add(project)
    db_session.flush()
    now = datetime.now(timezone.utc)
    succeeded = PipelineRun(
        pipeline_name="project-analysis",
        project_id=project.id,
        status=PipelineRunStatus.SUCCEEDED,
        completed_at=now,
        config_snapshot={},
        result_summary={},
    )
    report_generation = PipelineRun(
        pipeline_name="formal-report",
        project_id=project.id,
        status=PipelineRunStatus.SUCCEEDED,
        completed_at=now,
        config_snapshot={},
        result_summary={},
    )
    failed = PipelineRun(
        pipeline_name="project-analysis",
        project_id=project.id,
        status=PipelineRunStatus.FAILED,
        error_type="crawl_timeout",
        error_message="provider response must never reach Copilot",
        retryable=True,
        config_snapshot={},
        result_summary={},
    )
    db_session.add_all([succeeded, report_generation, failed])
    db_session.flush()
    report = FormalReport(
        project_id=project.id,
        source_pipeline_run_id=succeeded.id,
        generation_pipeline_run_id=report_generation.id,
        language=FormalReportLanguage.EN,
        status=FormalReportStatus.COMPLETED,
        document_number="COPILOT-REPORT-1",
        archive_version=1,
        source_snapshot={},
        narrative={},
        file_name="report.pdf",
        generated_at=now,
    )
    db_session.add(report)
    db_session.flush()

    report_data, _ = resolve_screen_data(
        db_session,
        screen_context={"screen_type": "reports"},
        project_id=project.id,
        query="Is my latest report ready?",
        locale="en",
    )
    history_data, _ = resolve_screen_data(
        db_session,
        screen_context={"screen_type": "history"},
        project_id=project.id,
        query="Why did my latest analysis fail?",
        locale="en",
    )

    assert report_data is not None
    latest_report = cast(dict[str, object], report_data["latest_report"])
    assert latest_report == {
        "report_id": str(report.id),
        "status": "completed",
        "language": "en",
        "created_at": latest_report["created_at"],
        "generated_at": now.isoformat(),
        "pdf_ready": True,
    }
    assert history_data is not None
    latest_failed = cast(dict[str, object], history_data["latest_failed_run"])
    assert latest_failed["failure_code"] == "crawl_timeout"
    assert "provider response" not in str(history_data)


def test_recommendation_screen_data_orders_current_tasks_and_scopes_project(db_session) -> None:
    project = _screen_project("Recommendation project", "recommendation.example.org")
    other_project = _screen_project("Other recommendation project", "other-recommendation.example.org")
    db_session.add_all([project, other_project])
    db_session.flush()
    page = URL(project_id=project.id, url="https://recommendation.example.org/page", status=URLStatus.DONE)
    other_page = URL(project_id=other_project.id, url="https://other-recommendation.example.org/page", status=URLStatus.DONE)
    db_session.add_all([page, other_page])
    db_session.flush()
    db_session.add_all(
        [
            RecommendationTask(
                project_id=project.id, url_id=page.id, source_fingerprint=f"current-{index}",
                description=f"Current task {index}", priority=priority,
                status=RecommendationStatus.OPEN, is_current=True,
            )
            for index, priority in enumerate(
                [RecommendationPriority.LOW, RecommendationPriority.HIGH, RecommendationPriority.MEDIUM, RecommendationPriority.HIGH]
            )
        ]
        + [
            RecommendationTask(
                project_id=other_project.id, url_id=other_page.id, source_fingerprint="foreign",
                description="Foreign task", priority=RecommendationPriority.HIGH,
                status=RecommendationStatus.OPEN, is_current=True,
            ),
            RecommendationTask(
                project_id=project.id, url_id=page.id, source_fingerprint="dismissed",
                description="Dismissed task", priority=RecommendationPriority.HIGH,
                status=RecommendationStatus.DISMISSED, is_current=True,
            ),
        ]
    )
    db_session.flush()

    data, actions = resolve_screen_data(
        db_session,
        screen_context={"screen_type": "recommendations"},
        project_id=project.id,
        query="What should I do first?",
        locale="en",
    )

    assert data is not None
    assert data["open_count"] == 3
    tasks = cast(list[dict[str, object]], data["tasks"])
    assert [task["priority"] for task in tasks] == ["high", "high", "medium"]
    assert all("Foreign" not in str(task["description"]) for task in tasks)
    assert all(str(other_project.id) not in action["href"] for action in actions)


def test_selected_pdf_screen_data_exposes_only_compact_project_scoped_details(db_session) -> None:
    project = _screen_project("PDF project", "pdf.example.org")
    other_project = _screen_project("Other PDF project", "other-pdf.example.org")
    db_session.add_all([project, other_project])
    db_session.flush()
    document = PdfDocument(
        project_id=project.id,
        pdf_url="https://pdf.example.org/guide.pdf",
        status=PdfDocumentStatus.PARSED,
    )
    foreign_document = PdfDocument(
        project_id=other_project.id,
        pdf_url="https://other-pdf.example.org/private.pdf",
        status=PdfDocumentStatus.PARSED,
    )
    db_session.add_all([document, foreign_document])
    db_session.flush()
    snapshot = PdfContentSnapshot(
        pdf_document_id=document.id,
        content_hash="a" * 64,
        text_content="Raw PDF content must not be exposed",
        extractor_version="test",
        page_count=4,
        is_complete=True,
        pages_needing_ocr=[2],
        pages_ocr_processed=[2],
        fetched_at=datetime.now(timezone.utc),
    )
    db_session.add(snapshot)
    db_session.flush()
    db_session.add(
        PdfLlmEvaluationRun(
            project_id=project.id,
            pdf_document_id=document.id,
            pdf_content_snapshot_id=snapshot.id,
            status="completed",
            provider="test",
            model="test",
            chunk_prompt_template="secret prompt",
            aggregation_prompt_template="secret prompt",
            executive_summary="Raw executive summary must not be exposed",
            gaps=["Gap one", "Gap two", "Gap three", "Gap four"],
            recommendations=[{"recommendation": "Recommendation one"}],
            started_at=datetime.now(timezone.utc),
        )
    )
    db_session.flush()

    data, _ = resolve_screen_data(
        db_session,
        screen_context={"screen_type": "research_pdf", "screen_param": str(document.id)},
        project_id=project.id,
        query="What is the PDF status?",
        locale="en",
    )
    foreign_data, _ = resolve_screen_data(
        db_session,
        screen_context={"screen_type": "research_pdf", "screen_param": str(foreign_document.id)},
        project_id=project.id,
        query="What is the PDF status?",
        locale="en",
    )

    assert data is not None
    pdf = cast(dict[str, object], data["pdf"])
    assert pdf["page_count"] == 4
    assert pdf["ocr_required"] is True
    assert pdf["ocr_processed"] is True
    assert len(cast(list[str], pdf["gaps"])) == 3
    assert "Raw PDF content" not in str(data)
    assert "Raw executive summary" not in str(data)
    assert "secret prompt" not in str(data)
    assert foreign_data is None


def test_geo_score_uses_only_the_latest_completed_project_evaluation(db_session) -> None:
    project = _screen_project("Score project", "score.example.org")
    db_session.add(project)
    db_session.flush()
    page = URL(project_id=project.id, url="https://score.example.org/page", status=URLStatus.DONE)
    db_session.add(page)
    db_session.flush()
    now = datetime.now(timezone.utc)
    html_run = LLMPageEvaluationRun(
        project_id=project.id, url_id=page.id, page_url=page.url, content_snapshot="not exposed",
        status="completed", provider="test", model="test", trigger_source="test", started_at=now,
    )
    db_session.add(html_run)
    db_session.flush()
    aggregate = PageContentEvaluationRun(
        project_id=project.id, url_id=page.id, html_evaluation_run_id=html_run.id,
        input_hash="aggregate-score", status="completed", provider="test", model="test",
        prompt_template="test", started_at=now,
    )
    criterion = LLMCriterion(code="evidence", name="Evidence", description="test")
    db_session.add_all([aggregate, criterion])
    db_session.flush()
    step_run = LLMStepRun(
        project_id=project.id, url_id=page.id, criterion_id=criterion.id,
        page_evaluation_run_id=html_run.id, status=LLMStepRunStatus.COMPLETED,
        provider="test", started_at=now,
    )
    db_session.add(step_run)
    db_session.flush()
    db_session.add(LLMStepResult(step_run_id=step_run.id, score=2, score_max=10))
    db_session.add(
        ProjectContentEvaluationRun(
            project_id=project.id, page_evaluation_run_ids=[str(aggregate.id)], input_hash="latest-score",
            status="completed", provider="test", model="test", prompt_template="test", final_score=50,
            started_at=now, finished_at=now,
        )
    )
    db_session.flush()

    data, _ = resolve_screen_data(
        db_session,
        screen_context={"screen_type": "geo_score"},
        project_id=project.id,
        query="What is the weakest criterion?",
        locale="en",
    )

    assert data is not None
    assert cast(list[dict[str, object]], data["weakest_criteria"]) == [
        {"code": "evidence", "name": "Evidence", "score": 20.0, "page_count": 1}
    ]


def _screen_project(name: str, domain: str) -> Project:
    return Project(
        name=name,
        domain=domain,
        base_url=f"https://{domain}",
        website_url=f"https://{domain}",
        sitemap_url="",
        status=ProjectStatus.ACTIVE,
        keywords=[],
        data_sources=[],
        allowed_hosts=[domain],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
