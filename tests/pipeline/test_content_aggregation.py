from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

import packages.core.db.models  # noqa: F401
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from packages.core.db.models.Base import Base
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.PageContentEvaluationRun import PageContentEvaluationRun
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfDocument import PdfDocument, PdfDocumentStatus
from packages.core.db.models.PdfDocumentSource import PdfDocumentSource
from packages.core.db.models.PdfLlmEvaluationRun import PdfLlmEvaluationRun
from packages.core.db.models.Project import Project
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from flows.llm_scoring.client import LLMGeneration
from flows.llm_scoring.content_aggregation import ContentAggregationEvaluator


@dataclass
class FakeClient:
    responses: list[str]
    provider: str = "fake"
    model: str = "fake-model"

    def generate(self, prompt: str) -> str:
        return self.responses.pop(0)

    def generate_with_usage(self, prompt: str) -> LLMGeneration:
        return LLMGeneration(
            text=self.generate(prompt),
            input_tokens=10,
            output_tokens=5,
            total_tokens=15,
            estimated_cost=Decimal("0.001"),
            cost_currency="USD",
        )


def test_page_aggregation_returns_pdf_group_and_combined_result_and_reuses() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, html_evaluation = _create_page(session)
        _create_pdf_evaluation(session, project, page, "b.pdf", score=90)
        _create_pdf_evaluation(session, project, page, "c.pdf", score=50)
        client = FakeClient([_page_response()])

        evaluator = ContentAggregationEvaluator(sleep=lambda _: None)
        first = evaluator.aggregate_pages(
            session,
            project_id=project.id,
            url_ids=[page.id],
            client=client,
        )[0]
        second = evaluator.aggregate_pages(
            session,
            project_id=project.id,
            url_ids=[page.id],
            client=client,
        )[0]

        assert first.status == "completed"
        assert first.linked_pdf_count == 2
        assert first.input_tokens == 10
        assert second.reused is True
        assert second.input_tokens == 0
        assert client.responses == []
        stored = session.get(PageContentEvaluationRun, first.evaluation_run_id)
        assert stored is not None
        assert stored.html_evaluation_run_id == html_evaluation.id
        assert stored.result_payload["pdf_overview"]["overall_score"] == 77
        assert stored.result_payload["combined_page_evaluation"]["pdf_contributions"]


def test_page_aggregation_waits_for_partial_pdf_without_calling_llm() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, _ = _create_page(session)
        _create_pdf_evaluation(session, project, page, "partial.pdf", score=60, status="partial")
        client = FakeClient([])

        summary = ContentAggregationEvaluator(sleep=lambda _: None).aggregate_pages(
            session,
            project_id=project.id,
            url_ids=[page.id],
            client=client,
        )[0]

        assert summary.status == "waiting_for_inputs"
        assert client.responses == []


def test_page_aggregation_waits_when_linked_pdf_snapshot_is_missing() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, _ = _create_page(session)
        document = PdfDocument(
            project_id=project.id,
            pdf_url="https://example.edu/not-normalized.pdf",
            status=PdfDocumentStatus.PENDING,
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
        client = FakeClient([])

        summary = ContentAggregationEvaluator(sleep=lambda _: None).aggregate_pages(
            session,
            project_id=project.id,
            url_ids=[page.id],
            client=client,
        )[0]

        assert summary.status == "waiting_for_inputs"
        assert summary.linked_pdf_count == 1
        stored = session.get(PageContentEvaluationRun, summary.evaluation_run_id)
        assert stored is not None
        assert "Normalized PDF snapshot is missing" in (stored.error_message or "")
        assert client.responses == []


def test_project_aggregation_uses_completed_page_results_and_reuses() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, html_evaluation = _create_page(session)
        page_run = PageContentEvaluationRun(
            project_id=project.id,
            url_id=page.id,
            html_evaluation_run_id=html_evaluation.id,
            pdf_evaluation_run_ids=[],
            input_hash="a" * 64,
            status="completed",
            provider="fake",
            model="fake-model",
            prompt_template="prompt",
            result_payload={"combined_page_evaluation": {"overall_score": 80}},
            final_score=80,
            summary="Page summary",
            gaps=[],
            recommendations=[],
            started_at=datetime.now(timezone.utc),
            finished_at=datetime.now(timezone.utc),
        )
        session.add(page_run)
        session.flush()
        client = FakeClient([_project_response()])
        evaluator = ContentAggregationEvaluator(sleep=lambda _: None)

        first = evaluator.aggregate_project(
            session,
            project_id=project.id,
            page_evaluation_run_ids=[page_run.id],
            client=client,
        )
        second = evaluator.aggregate_project(
            session,
            project_id=project.id,
            page_evaluation_run_ids=[page_run.id],
            client=client,
        )

        assert first.status == "completed"
        assert second.reused is True
        assert client.responses == []
        stored = session.get(ProjectContentEvaluationRun, first.evaluation_run_id)
        assert stored is not None
        assert stored.final_score == 79


def _session_factory():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def _create_page(session):
    project = Project(
        name="Project",
        domain=f"{uuid4()}.example.edu",
        base_url="https://example.edu",
        website_url="https://example.edu",
    )
    session.add(project)
    session.flush()
    page = URL(
        project_id=project.id,
        url="https://example.edu/apply",
        status=URLStatus.DONE,
        last_crawled=datetime.now(timezone.utc),
    )
    session.add(page)
    session.flush()
    snapshot = URLContentSnapshot(
        url_id=page.id,
        text_content="Application overview",
        source_hash="1" * 64,
        extractor_version="test",
        is_complete=True,
        fetched_at=datetime.now(timezone.utc),
    )
    session.add(snapshot)
    html_evaluation = LLMPageEvaluationRun(
        project_id=project.id,
        url_id=page.id,
        page_url=page.url,
        content_snapshot="Application overview",
        status="completed",
        provider="fake",
        model="fake-model",
        trigger_source="test",
        final_score=70,
        final_score_max=100,
        summary="HTML summary",
        gaps=["Dates missing"],
        recommendations=["Add dates"],
        started_at=datetime.now(timezone.utc),
        finished_at=datetime.now(timezone.utc),
    )
    session.add(html_evaluation)
    session.flush()
    return project, page, html_evaluation


def _create_pdf_evaluation(session, project, page, file_name, *, score, status="completed"):
    document = PdfDocument(
        project_id=project.id,
        pdf_url=f"https://example.edu/{file_name}",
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
    snapshot = PdfContentSnapshot(
        pdf_document_id=document.id,
        content_hash=str(uuid4()).replace("-", ""),
        markdown_content="# PDF",
        text_content="PDF content",
        title=file_name,
        file_name=file_name,
        page_count=1,
        extractor_version="test+normalize-v1",
        is_complete=True,
        fetched_at=datetime.now(timezone.utc),
    )
    session.add(snapshot)
    session.flush()
    evaluation = PdfLlmEvaluationRun(
        project_id=project.id,
        pdf_document_id=document.id,
        pdf_content_snapshot_id=snapshot.id,
        status=status,
        provider="fake",
        model="fake-model",
        chunk_prompt_template="chunk",
        aggregation_prompt_template="aggregate",
        aggregation_status="completed" if status == "completed" else "failed",
        final_score=score,
        executive_summary=f"{file_name} summary",
        gaps=[],
        recommendations=[],
        result_payload={"strongest_topics": [file_name]},
        started_at=datetime.now(timezone.utc),
        finished_at=datetime.now(timezone.utc),
    )
    session.add(evaluation)
    session.flush()
    return evaluation


def _page_response() -> str:
    return json.dumps(
        {
            "pdf_overview": {
                "status": "completed",
                "pdf_count": 2,
                "completed_count": 2,
                "overall_score": 77,
                "summary": "The PDFs complement each other.",
                "strengths": ["Detailed requirements"],
                "gaps": ["Dates are fragmented"],
                "recommendations": [],
            },
            "combined_page_evaluation": {
                "overall_score": 81,
                "summary": "The linked PDFs fill important HTML gaps.",
                "html_strengths": ["Clear overview"],
                "html_gaps": ["Dates missing"],
                "pdf_contributions": ["PDFs provide application dates"],
                "cross_content_issues": ["Details are fragmented"],
                "recommendations": [],
            },
        }
    )


def _project_response() -> str:
    return json.dumps(
        {
            "overall_score": 79,
            "summary": "The site has useful but fragmented content.",
            "strongest_topics": ["Admissions"],
            "recurring_gaps": ["Dates are not visible in HTML"],
            "prioritized_recommendations": [],
        }
    )
