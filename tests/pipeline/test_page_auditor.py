from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

import packages.core.db.models  # noqa: F401
from flows.page_audit.auditor import audit_project_pages
from flows.page_audit.signals import AUDIT_VERSION
from packages.core.db.models.Base import Base
from packages.core.db.models.PageAuditRun import PageAuditRun, PageAuditRunStatus
from packages.core.db.models.PageSignal import PageSignal, PageSignalStatus
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot


GERMAN_BODY = (
    "Der Studiengang vermittelt die Grundlagen der Informatik und wird mit einem Bachelor "
    "abgeschlossen. Die Bewerbung ist online möglich."
)


def test_audit_persists_a_run_with_its_signals() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project, path="/studium")

        summaries = audit_project_pages(session=session, project_id=project.id)

        assert len(summaries) == 1
        assert summaries[0].url_id == page.id
        assert summaries[0].status == PageAuditRunStatus.COMPLETED.value

        run = session.scalar(select(PageAuditRun))
        assert run is not None
        assert run.audit_version == AUDIT_VERSION
        assert run.declared_language == "de"
        assert run.detected_language == "de"
        assert run.completed_at is not None

        signals = list(session.scalars(select(PageSignal)).all())
        assert len(signals) == summaries[0].signal_count
        assert {signal.signal_key for signal in signals} == {
            "language.metadata",
            "language.hreflang",
            "language.en_parity",
            "structured_data.formats",
            "structured_data.json_ld_parse",
            "schema.course",
            "schema.faq_page",
            "schema.educational_occupational_program",
        }
        assert all(signal.fingerprint for signal in signals)


def test_unchanged_pages_are_not_audited_again() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project = _create_project(session)
        _create_url(session, project=project, path="/studium")

        assert len(audit_project_pages(session=session, project_id=project.id)) == 1
        assert audit_project_pages(session=session, project_id=project.id) == []
        assert len(list(session.scalars(select(PageAuditRun)).all())) == 1


def test_a_new_content_snapshot_is_audited_again() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project, path="/studium")
        audit_project_pages(session=session, project_id=project.id)

        _add_snapshot(session, page=page, html=_html(GERMAN_BODY), fetched_at=_later())
        session.flush()

        summaries = audit_project_pages(session=session, project_id=project.id)

        assert len(summaries) == 1
        assert len(list(session.scalars(select(PageAuditRun)).all())) == 2


def test_force_replaces_the_existing_audit_of_a_snapshot() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project = _create_project(session)
        _create_url(session, project=project, path="/studium")
        first = audit_project_pages(session=session, project_id=project.id)

        second = audit_project_pages(session=session, project_id=project.id, force=True)

        assert len(second) == 1
        assert second[0].audit_run_id != first[0].audit_run_id
        assert len(list(session.scalars(select(PageAuditRun)).all())) == 1


def test_cross_page_checks_see_pages_outside_the_requested_scope() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project = _create_project(session)
        german = _create_url(
            session,
            project=project,
            path="/studium",
            head='<link rel="alternate" hreflang="en" href="https://www.thws.de/en/studium">',
        )
        _create_url(
            session,
            project=project,
            path="/en/studium",
            language="en",
            head='<link rel="alternate" hreflang="de" href="https://www.thws.de/studium">',
        )

        audit_project_pages(session=session, project_id=project.id, url_ids=[german.id])

        runs = list(session.scalars(select(PageAuditRun)).all())
        assert len(runs) == 1
        hreflang = session.scalar(
            select(PageSignal).where(PageSignal.signal_key == "language.hreflang")
        )
        assert hreflang is not None
        assert hreflang.status is PageSignalStatus.VALID


def test_pages_without_stored_html_are_not_audited() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project = _create_project(session)
        _create_url(session, project=project, path="/leer", html="")

        assert audit_project_pages(session=session, project_id=project.id) == []


def test_a_failing_detector_marks_the_run_failed_without_losing_other_signals() -> None:
    class BrokenDetector:
        name = "broken"
        version = "1.0.0"

        def detect(self, document, context):
            raise RuntimeError("detector exploded")

    from flows.page_audit.detectors import DETECTORS

    session_factory = _build_session_factory()
    with session_factory() as session:
        project = _create_project(session)
        _create_url(session, project=project, path="/studium")

        summaries = audit_project_pages(
            session=session,
            project_id=project.id,
            detectors=(*DETECTORS, BrokenDetector()),
        )

        assert summaries[0].status == PageAuditRunStatus.FAILED.value
        assert summaries[0].signal_count > 0
        run = session.scalar(select(PageAuditRun))
        assert run is not None
        assert "broken" in (run.failure_summary or "")


def _build_session_factory():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, expire_on_commit=False)


def _create_project(session) -> Project:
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
    session,
    *,
    project: Project,
    path: str,
    language: str = "de",
    head: str = "",
    html: str | None = None,
) -> URL:
    crawled_at = datetime(2026, 6, 24, tzinfo=timezone.utc)
    page = URL(
        id=uuid4(),
        project_id=project.id,
        url=f"https://www.thws.de{path}",
        status=URLStatus.DONE,
        last_crawled=crawled_at,
    )
    session.add(page)
    _add_snapshot(
        session,
        page=page,
        html=_html(GERMAN_BODY, language=language, head=head) if html is None else html,
        fetched_at=crawled_at,
    )
    session.flush()
    return page


def _add_snapshot(session, *, page: URL, html: str, fetched_at: datetime) -> None:
    session.add(
        URLContentSnapshot(
            id=uuid4(),
            url_id=page.id,
            raw_html=html,
            text_content=GERMAN_BODY,
            h1="Studium",
            title="Studium",
            source_hash=str(uuid4()).replace("-", ""),
            final_url=page.url,
            status_code=200,
            content_type="text/html",
            content_length=len(html),
            extractor_version="test",
            is_complete=True,
            fetched_at=fetched_at,
        )
    )


def _html(body: str, *, language: str = "de", head: str = "") -> str:
    return f'<html lang="{language}"><head>{head}</head><body><p>{body}</p></body></html>'


def _later() -> datetime:
    return datetime(2026, 7, 24, tzinfo=timezone.utc)
