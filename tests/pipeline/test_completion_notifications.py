from __future__ import annotations

from contextlib import contextmanager
from uuid import uuid4

from packages.core.db.models.AdminUser import AdminUser
from packages.core.db.models.Project import Project
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.email import EmailMessage
from packages.core.pipeline_orchestration.completion_notifications import (
    deliver_pipeline_completion_notification,
)
from packages.core.pipeline_runs import CompletionNotificationStatus, PipelineRunStatus
from services.api.src.auth.services import update_profile


@contextmanager
def _session_context(session):
    yield session
    session.flush()


class FakeEmailService:
    def __init__(self, error: Exception | None = None) -> None:
        self.error = error
        self.messages: list[EmailMessage] = []

    def send(self, message: EmailMessage) -> None:
        if self.error is not None:
            raise self.error
        self.messages.append(message)


def _project(db_session) -> Project:
    project = Project(
        name="Example project",
        domain=f"{uuid4()}.example.com",
        base_url="https://example.com",
        website_url="https://example.com",
        sitemap_url="https://example.com/sitemap.xml",
        keywords=[],
        data_sources=[],
        allowed_hosts=["example.com"],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
    db_session.add(project)
    db_session.flush()
    return project


def _completed_run(db_session, *, triggered_by_user_id=None):
    project = _project(db_session)
    pipeline_run = PipelineRunRepository.create_queued(
        db_session, "project-analysis", project_id=project.id, triggered_by_user_id=triggered_by_user_id
    )
    PipelineRunRepository.transition_status(db_session, pipeline_run, PipelineRunStatus.SUCCEEDED)
    db_session.flush()
    return pipeline_run


def test_completion_notification_sends_once(db_session, mocker, monkeypatch) -> None:
    admin_user = AdminUser(username="admin", email="admin@example.com", password_hash="hash", singleton_key=1)
    db_session.add(admin_user)
    db_session.flush()
    pipeline_run = _completed_run(db_session, triggered_by_user_id=admin_user.id)
    monkeypatch.setenv("PIPELINE_EMAIL_NOTIFICATIONS_ENABLED", "true")
    mocker.patch(
        "packages.core.pipeline_orchestration.completion_notifications.get_session",
        side_effect=lambda: _session_context(db_session),
    )
    sender = FakeEmailService()

    assert deliver_pipeline_completion_notification(pipeline_run.id, email_service=sender) is True
    assert deliver_pipeline_completion_notification(pipeline_run.id, email_service=sender) is False
    assert len(sender.messages) == 1
    assert sender.messages[0].recipient == "admin@example.com"
    assert sender.messages[0].subject == "GEOlyse-Analyse abgeschlossen - Example project"
    assert "Projekt: Example project" in sender.messages[0].body
    assert "Erfolgreich abgeschlossen" in sender.messages[0].body
    assert sender.messages[0].html_body is not None
    assert "Ihre GEOlyse-Analyse ist abgeschlossen" in sender.messages[0].html_body
    assert pipeline_run.completion_notification_status == CompletionNotificationStatus.SENT
    assert pipeline_run.status == PipelineRunStatus.SUCCEEDED


def test_completion_notification_uses_latest_profile_email(db_session, mocker, monkeypatch) -> None:
    admin_user = AdminUser(
        username="admin",
        email="old@example.com",
        password_hash="hash",
        singleton_key=1,
    )
    db_session.add(admin_user)
    db_session.flush()
    pipeline_run = _completed_run(db_session, triggered_by_user_id=admin_user.id)
    update_profile(db_session, admin_user, email="NEW@Example.COM")
    monkeypatch.setenv("PIPELINE_EMAIL_NOTIFICATIONS_ENABLED", "true")
    mocker.patch(
        "packages.core.pipeline_orchestration.completion_notifications.get_session",
        side_effect=lambda: _session_context(db_session),
    )
    sender = FakeEmailService()

    assert deliver_pipeline_completion_notification(pipeline_run.id, email_service=sender) is True
    assert [message.recipient for message in sender.messages] == ["new@example.com"]


def test_completion_notification_skips_missing_email(db_session, mocker, monkeypatch) -> None:
    admin_user = AdminUser(username="admin", password_hash="hash", singleton_key=1)
    db_session.add(admin_user)
    db_session.flush()
    pipeline_run = _completed_run(db_session, triggered_by_user_id=admin_user.id)
    monkeypatch.setenv("PIPELINE_EMAIL_NOTIFICATIONS_ENABLED", "true")
    mocker.patch(
        "packages.core.pipeline_orchestration.completion_notifications.get_session",
        side_effect=lambda: _session_context(db_session),
    )
    sender = FakeEmailService()

    assert deliver_pipeline_completion_notification(pipeline_run.id, email_service=sender) is False
    assert sender.messages == []
    assert pipeline_run.completion_notification_status == CompletionNotificationStatus.SKIPPED
    assert pipeline_run.status == PipelineRunStatus.SUCCEEDED


def test_completion_notification_failure_preserves_pipeline_success(
    db_session, mocker, monkeypatch
) -> None:
    admin_user = AdminUser(username="admin", email="admin@example.com", password_hash="hash", singleton_key=1)
    db_session.add(admin_user)
    db_session.flush()
    pipeline_run = _completed_run(db_session, triggered_by_user_id=admin_user.id)
    monkeypatch.setenv("PIPELINE_EMAIL_NOTIFICATIONS_ENABLED", "true")
    mocker.patch(
        "packages.core.pipeline_orchestration.completion_notifications.get_session",
        side_effect=lambda: _session_context(db_session),
    )

    assert (
        deliver_pipeline_completion_notification(
            pipeline_run.id, email_service=FakeEmailService(RuntimeError("provider unavailable"))
        )
        is False
    )
    assert pipeline_run.completion_notification_status == CompletionNotificationStatus.FAILED
    assert pipeline_run.completion_notification_last_error == "provider unavailable"
    assert pipeline_run.status == PipelineRunStatus.SUCCEEDED
