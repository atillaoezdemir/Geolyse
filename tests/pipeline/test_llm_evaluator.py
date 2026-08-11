from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

import packages.core.db.models  # noqa: F401
from packages.core.db.models.Base import Base
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.LLMStepResult import LLMStepResult
from packages.core.db.models.LLMStepRun import LLMStepRun
from packages.core.db.models.Project import Project, ProjectStatus
from packages.core.db.models.URL import URL, URLStatus
from services.pipeline.src.flows.llm_scoring.evaluator import evaluate_project_pages


@dataclass
class FakeLLMClient:
    responses: list[str]
    provider: str = "fake"
    model: str = "fake-model"

    def generate(self, prompt: str) -> str:
        return self.responses.pop(0)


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

        summaries = evaluate_project_pages(
            session=session,
            project_id=project.id,
            client=client,
            limit=1,
            force=True,
        )
        session.commit()

        assert len(summaries) == 1
        assert summaries[0].status == "completed"
        assert summaries[0].final_score == 23.81

        evaluation = session.scalar(select(LLMPageEvaluationRun).limit(1))
        assert evaluation is not None
        assert evaluation.page_url == page.url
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


def _create_url(session, project: Project) -> URL:
    page = URL(
        id=uuid4(),
        project_id=project.id,
        url="https://www.thws.de/contact/",
        h1="Contact",
        first_500_words="Contact the office for questions.",
        status=URLStatus.DONE,
        last_crawled=datetime(2026, 6, 24, tzinfo=timezone.utc),
    )
    session.add(page)
    return page
