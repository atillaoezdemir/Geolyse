from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

import packages.core.db.models  # noqa: F401
from packages.core.db.models.Base import Base
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.models.LLMStepRun import LLMStepRun, LLMStepRunStatus
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from flows.llm_scoring.evaluator import evaluate_project_pages


@dataclass
class FakeLLMClient:
    responses: list[str]
    provider: str = "fake"
    model: str = "fake-model"

    def generate(self, prompt: str) -> str:
        return self.responses.pop(0)


@dataclass
class FailingLLMClient:
    provider: str = "fake"
    model: str = "fake-model"
    call_count: int = 0

    def generate(self, prompt: str) -> str:
        self.call_count += 1
        raise TimeoutError("provider timed out")


@dataclass
class DeterministicLLMClient:
    provider: str = "fake"
    model: str = "fake-model"

    def generate(self, prompt: str) -> str:
        if "classify it into exactly one" in prompt:
            return "CONTENT TYPE: Kontakt & Termine\nREASONING: Contact data.\nCONFIDENCE: High"
        if "generate the 7 most realistic questions" in prompt:
            return "1. Who can I contact?\n2. What are the office hours?"
        if "evaluate how completely" in prompt:
            return _coverage_response()
        if "identify every relationship" in prompt:
            return _relationship_response()
        if "evaluate how well each relationship" in prompt:
            return _relationship_score_response()
        raise AssertionError(f"Unexpected prompt: {prompt[:80]}")


@dataclass
class CapturingDeterministicLLMClient(DeterministicLLMClient):
    prompts: list[str] | None = None

    def generate(self, prompt: str) -> str:
        if self.prompts is None:
            self.prompts = []
        self.prompts.append(prompt)
        return super().generate(prompt)


class TrackingSessionFactory:
    def __init__(self, raw_session_factory) -> None:
        self.raw_session_factory = raw_session_factory
        self.active_session_count = 0

    @contextmanager
    def __call__(self):
        session = self.raw_session_factory()
        self.active_session_count += 1
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            self.active_session_count -= 1
            session.close()


class SessionCheckingLLMClient:
    provider = "fake"
    model = "fake-model"

    def __init__(self, session_factory: TrackingSessionFactory) -> None:
        self.session_factory = session_factory
        self.observed_running_steps: list[str] = []

    def generate(self, prompt: str) -> str:
        assert self.session_factory.active_session_count == 0
        session = self.session_factory.raw_session_factory()
        try:
            evaluation = session.scalar(select(LLMPageEvaluationRun).limit(1))
            step_run = session.scalar(
                select(LLMStepRun)
                .where(LLMStepRun.status == LLMStepRunStatus.RUNNING)
                .order_by(LLMStepRun.started_at.desc())
                .limit(1)
            )
            assert evaluation is not None
            assert evaluation.status == LLMStepRunStatus.RUNNING
            assert step_run is not None
            self.observed_running_steps.append(str(step_run.step_code))
        finally:
            session.close()
        return DeterministicLLMClient().generate(prompt)


class PageSelectiveLLMClient:
    provider = "fake"
    model = "fake-model"

    def generate(self, prompt: str) -> str:
        if "FAIL_PAGE" in prompt:
            raise ValueError("page-specific provider failure")
        return DeterministicLLMClient().generate(prompt)


def test_evaluate_project_page_persists_raw_and_parsed_step_outputs() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project)
        client = FakeLLMClient(
            responses=[
                "CONTENT TYPE: Kontakt & Termine\nREASONING: Contact data.\nCONFIDENCE: High",
                "1. Who can I contact?\n2. What are the office hours?",
                """QUESTION 1: Who can I contact?
COVERAGE: Full
REASONING: It lists the office.
SCORE: 2
TOTAL SCORE: 2 / 14
STRONGEST AREA: Contact is clear.
CRITICAL GAP: Office hours are missing.
RECOMMENDATION: Add office hours.""",
                """RELATIONSHIP 1:
TYPE: Service → Problem
ENTITIES: Office → student questions
QUOTE: Contact the office for questions.
EXPLICITNESS: Explicit — stated directly
RELATIONSHIP COUNT: 1
MISSING TYPES: Claim → Evidence""",
                """RELATIONSHIP 1: Office → student questions
STRENGTH: Moderate — present but vague or dependent on context
REASONING: It connects office and questions.
SCORE: 1
RELATIONSHIP COUNT: 1
TOTAL SCORE: 1 / 3
STRONGEST RELATIONSHIP: Office to student questions.
CRITICAL GAP: Claim → Evidence
RECOMMENDATION: Add evidence."""
            ]
        )

        summaries = _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=client,
            limit=1,
            force=True,
        )
        session.commit()

        assert len(summaries) == 1
        assert summaries[0].status == "completed"
        assert summaries[0].final_score is None
        assert summaries[0].scored_criteria == 2

        evaluation = session.scalar(select(LLMPageEvaluationRun).limit(1))
        assert evaluation is not None
        assert evaluation.page_url == page.url
        assert evaluation.final_score is None
        assert evaluation.final_score_max is None
        assert evaluation.gaps == ["Office hours are missing.", "Claim → Evidence"]

        step_runs = list(session.scalars(select(LLMStepRun).order_by(LLMStepRun.started_at)).all())
        assert [run.step_code for run in step_runs] == [
            "detectContentType",
            "generateQuestions",
            "scoreCoverage",
            "extractRelationships",
            "scoreRelationshipDepth",
        ]

        results = list(session.scalars(select(LLMStepResult)).all())
        assert all(result.raw_response for result in results)
        assert all(result.parsed_output for result in results)

        criteria = list(session.scalars(select(LLMCriterion)).all())
        assert criteria
        assert all(criterion.weight is None for criterion in criteria)


def test_llm_calls_have_no_open_session_and_observe_durable_running_state() -> None:
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    tracking_factory = TrackingSessionFactory(sessionmaker(bind=engine, expire_on_commit=False))

    with tracking_factory() as session:
        project = _create_project(session)
        _create_url(session, project=project)

    client = SessionCheckingLLMClient(tracking_factory)
    summaries = evaluate_project_pages(
        project_id=project.id,
        client=client,
        limit=1,
        force=True,
        session_factory=tracking_factory,
    )

    assert summaries[0].status == "completed"
    assert client.observed_running_steps == [
        "detectContentType",
        "generateQuestions",
        "scoreCoverage",
        "extractRelationships",
        "scoreRelationshipDepth",
    ]


def test_provider_failure_produces_failed_evaluation_without_score() -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        _create_url(session, project=project)

        summaries = _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=FailingLLMClient(),
            limit=1,
            force=True,
        )

        assert len(summaries) == 1
        assert summaries[0].status == "failed"
        assert summaries[0].final_score is None
        assert summaries[0].scored_criteria == 0

        evaluation = session.scalar(select(LLMPageEvaluationRun).limit(1))
        assert evaluation is not None
        assert evaluation.status == "failed"
        assert evaluation.final_score is None

        step_runs = list(session.scalars(select(LLMStepRun)).all())
        assert len(step_runs) == 1
        assert all(run.status == LLMStepRunStatus.FAILED for run in step_runs)


def test_provider_failure_halts_remaining_pages_in_batch() -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        _create_url(session, project=project)
        second_page = _create_url(session, project=project)
        second_page.url = "https://www.thws.de/admissions/"
        client = FailingLLMClient()

        summaries = _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=client,
            limit=2,
            force=True,
        )

        assert len(summaries) == 1
        assert summaries[0].provider_halted is True
        assert client.call_count == 1
        assert len(session.scalars(select(LLMPageEvaluationRun)).all()) == 1


def test_non_halting_page_failure_does_not_rollback_or_block_other_pages() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project = _create_project(session)
        completed_page = _create_url(session, project=project)
        failed_page = _create_url(session, project=project)
        failed_page.url = "https://www.thws.de/failed-page/"
        failed_page.last_crawled = datetime(2026, 6, 25, tzinfo=timezone.utc)
        failed_snapshot = session.scalar(
            select(URLContentSnapshot).where(URLContentSnapshot.url_id == failed_page.id)
        )
        assert failed_snapshot is not None
        failed_snapshot.text_content = "FAIL_PAGE"

        summaries = _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=PageSelectiveLLMClient(),
            limit=2,
            force=True,
        )

        assert summaries[0].url_id == failed_page.id
        assert summaries[0].status in {"failed", "partial"}
        assert (summaries[1].url_id, summaries[1].status) == (completed_page.id, "completed")
        persisted_statuses = list(
            session.scalars(
                select(LLMPageEvaluationRun.status).order_by(LLMPageEvaluationRun.started_at)
            ).all()
        )
        assert persisted_statuses[0] in {"failed", "partial"}
        assert persisted_statuses[1] == "completed"


def test_html_evaluator_uses_complete_snapshot_not_display_preview() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project)
        snapshot = session.scalar(select(URLContentSnapshot).where(URLContentSnapshot.url_id == page.id))
        assert snapshot is not None
        snapshot.text_content = " ".join(["word"] * 600) + " FULL_SNAPSHOT_SENTINEL"
        client = CapturingDeterministicLLMClient()

        _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=client,
            limit=1,
            force=True,
        )

        assert client.prompts is not None
        assert any("FULL_SNAPSHOT_SENTINEL" in prompt for prompt in client.prompts)


def test_malformed_scoring_output_produces_partial_evaluation() -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        _create_url(session, project=project)
        client = FakeLLMClient(
            responses=[
                "CONTENT TYPE: Kontakt & Termine\nREASONING: Contact data.\nCONFIDENCE: High",
                "1. Who can I contact?\n2. What are the office hours?",
                "This response does not follow the scoring contract.",
                _relationship_response(),
                _relationship_score_response(),
            ]
        )

        summaries = _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=client,
            limit=1,
            force=True,
        )

        assert len(summaries) == 1
        assert summaries[0].status == "partial"
        assert summaries[0].final_score is None
        assert summaries[0].scored_criteria == 1

        step_runs = list(session.scalars(select(LLMStepRun)).all())
        assert [run.status for run in step_runs].count(LLMStepRunStatus.PARSE_FAILED) == 1


def test_deterministic_response_replay_preserves_independent_criterion_scores() -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project)
        score_vectors = []

        for _ in range(3):
            summaries = _evaluate(
                session,
                session_factory,
                project_id=project.id,
                client=DeterministicLLMClient(),
                limit=1,
                force=True,
                url_ids=[page.id],
            )
            assert summaries[0].final_score is None
            rows = session.execute(
                select(LLMStepResult.score, LLMStepResult.score_max)
                .join(LLMStepRun, LLMStepRun.id == LLMStepResult.step_run_id)
                .where(LLMStepRun.page_evaluation_run_id == summaries[0].evaluation_run_id)
                .where(LLMStepResult.score.is_not(None))
                .order_by(LLMStepRun.step_code)
            ).all()
            score_vectors.append([(score, score_max) for score, score_max in rows])

        assert score_vectors == [
            [(2.0, 14.0), (1.0, 3.0)],
            [(2.0, 14.0), (1.0, 3.0)],
            [(2.0, 14.0), (1.0, 3.0)],
        ]


def test_changed_content_is_re_evaluated_without_force() -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project)

        first_run = _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=DeterministicLLMClient(),
            limit=1,
        )
        unchanged_run = _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=DeterministicLLMClient(),
            limit=1,
        )

        snapshot = session.scalar(select(URLContentSnapshot).where(URLContentSnapshot.url_id == page.id))
        assert snapshot is not None
        snapshot.text_content = "Contact the admissions office for application questions."
        snapshot.source_hash = str(uuid4()).replace("-", "")
        session.flush()
        changed_run = _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=DeterministicLLMClient(),
            limit=1,
        )

        assert len(first_run) == 1
        assert unchanged_run == []
        assert len(changed_run) == 1

        snapshots = list(
            session.scalars(
                select(LLMPageEvaluationRun.content_snapshot).order_by(
                    LLMPageEvaluationRun.started_at
                )
            ).all()
        )
        assert snapshots == [
            "Contact the office for questions.",
            "Contact the admissions office for application questions.",
        ]


def test_running_evaluation_is_not_started_twice_without_force() -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project)
        session.add(
            LLMPageEvaluationRun(
                project_id=project.id,
                url_id=page.id,
                content_type_id=None,
                page_url=page.url,
                content_snapshot="Contact the office for questions.",
                status="running",
                provider="fake",
                model="fake-model",
                trigger_source="manual",
                final_score=None,
                final_score_max=None,
                summary=None,
                gaps=[],
                recommendations=[],
                error_message=None,
                started_at=datetime(2026, 6, 24, tzinfo=timezone.utc),
                finished_at=None,
            )
        )
        session.flush()

        summaries = _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=DeterministicLLMClient(),
            limit=1,
        )

        assert summaries == []
        assert len(session.scalars(select(LLMPageEvaluationRun)).all()) == 1


def _coverage_response() -> str:
    return """QUESTION 1: Who can I contact?
COVERAGE: Full
REASONING: It lists the office.
SCORE: 2
TOTAL SCORE: 2 / 14
STRONGEST AREA: Contact is clear.
CRITICAL GAP: Office hours are missing.
RECOMMENDATION: Add office hours."""


def _relationship_response() -> str:
    return """RELATIONSHIP 1:
TYPE: Service → Problem
ENTITIES: Office → student questions
QUOTE: Contact the office for questions.
EXPLICITNESS: Explicit — stated directly
RELATIONSHIP COUNT: 1
MISSING TYPES: Claim → Evidence"""


def _relationship_score_response() -> str:
    return """RELATIONSHIP 1: Office → student questions
STRENGTH: Moderate — present but vague or dependent on context
REASONING: It connects office and questions.
SCORE: 1
RELATIONSHIP COUNT: 1
TOTAL SCORE: 1 / 3
STRONGEST RELATIONSHIP: Office to student questions.
CRITICAL GAP: Claim → Evidence
RECOMMENDATION: Add evidence."""


def test_failed_evaluations_are_discarded_once_a_newer_run_exists() -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        page = _create_url(session, project=project)
        stale_failure = LLMPageEvaluationRun(
            project_id=project.id,
            url_id=page.id,
            page_url=page.url,
            content_snapshot="",
            status="failed",
            provider="fake",
            model="fake-model",
            trigger_source="manual",
            gaps=[],
            recommendations=[],
            started_at=datetime(2026, 6, 1, tzinfo=timezone.utc),
        )
        session.add(stale_failure)
        session.flush()

        summaries = _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=DeterministicLLMClient(),
            limit=1,
            force=True,
        )

        remaining = list(session.scalars(select(LLMPageEvaluationRun.id)).all())
        assert remaining == [summaries[0].evaluation_run_id]


def test_a_failed_run_stays_when_it_is_the_newest_one() -> None:
    session_factory = _build_session_factory()

    with session_factory() as session:
        project = _create_project(session)
        _create_url(session, project=project)

        summaries = _evaluate(
            session,
            session_factory,
            project_id=project.id,
            client=FailingLLMClient(),
            limit=1,
            force=True,
        )

        assert summaries[0].status == "failed"
        remaining = list(session.scalars(select(LLMPageEvaluationRun.id)).all())
        assert remaining == [summaries[0].evaluation_run_id]



def _build_session_factory():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    raw_session_factory = sessionmaker(bind=engine, expire_on_commit=False)

    @contextmanager
    def session_factory():
        session = raw_session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    return session_factory


def _evaluate(session, session_factory, **kwargs) -> list:
    session.commit()
    return evaluate_project_pages(session_factory=session_factory, **kwargs)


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


def _create_url(session, project: Project) -> URL:
    page = URL(
        id=uuid4(),
        project_id=project.id,
        url="https://www.thws.de/contact/",
        status=URLStatus.DONE,
        last_crawled=datetime(2026, 6, 24, tzinfo=timezone.utc),
    )
    session.add(page)
    session.add(
        URLContentSnapshot(
            id=uuid4(),
            url_id=page.id,
            raw_html="<h1>Contact</h1><p>Contact the office for questions.</p>",
            text_content="Contact the office for questions.",
            h1="Contact",
            title="Contact",
            source_hash=str(uuid4()).replace("-", ""),
            final_url=page.url,
            status_code=200,
            content_type="text/html",
            content_length=50,
            extractor_version="test",
            is_complete=True,
            fetched_at=page.last_crawled,
        )
    )
    return page
