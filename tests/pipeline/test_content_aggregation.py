from __future__ import annotations

import json
from contextlib import contextmanager
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from uuid import uuid4

import packages.core.db.models  # noqa: F401
import pytest
from sqlalchemy import create_engine, select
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
from packages.core.db.models.PipelineRunContentEvaluation import PipelineRunContentEvaluation
from packages.core.db.models.URL import URL, URLStatus
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from packages.core.db.repositories.ProjectContentEvaluationRepository import (
    ProjectContentEvaluationRepository,
)
from flows.llm_scoring.client import LLMGeneration
from flows.llm_scoring.content_aggregation import (
    ContentAggregationEvaluator,
    ProjectEvaluationCoordinationTimeout,
    _ProjectEvaluationCoordination,
)


@dataclass
class FakeClient:
    responses: list[object]
    provider: str = "fake"
    model: str = "fake-model"
    on_generate: Callable[[], None] | None = None

    def generate(self, prompt: str) -> str:
        if self.on_generate is not None:
            self.on_generate()
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        assert isinstance(response, str)
        return response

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
        session.commit()
        client = FakeClient([_page_response()])

        evaluator = ContentAggregationEvaluator(
            sleep=lambda _: None,
            session_factory=_session_scope(session_factory),
        )
        first = evaluator.aggregate_pages(
            project_id=project.id,
            url_ids=[page.id],
            client=client,
        )[0]
        second = evaluator.aggregate_pages(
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


def test_page_aggregation_completes_with_partial_pdf_excluded_from_llm_input() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, _ = _create_page(session)
        _create_pdf_evaluation(session, project, page, "partial.pdf", score=60, status="partial")
        session.commit()
        client = FakeClient([_page_response_without_pdfs()])

        summary = ContentAggregationEvaluator(
            sleep=lambda _: None,
            session_factory=_session_scope(session_factory),
        ).aggregate_pages(
            project_id=project.id,
            url_ids=[page.id],
            client=client,
        )[0]

        assert summary.status == "completed"
        assert summary.unavailable_pdf_count == 1
        stored = session.get(PageContentEvaluationRun, summary.evaluation_run_id)
        assert stored is not None
        assert stored.result_payload["input_completeness"]["unavailable_pdfs"] == [
            {
                "pdf_document_id": str(
                    session.scalar(select(PdfDocument.id).where(PdfDocument.pdf_url.endswith("partial.pdf")))
                ),
                "url": "https://example.edu/partial.pdf",
                "status": "partial",
                "reason": "PDF evaluation is partial",
            }
        ]
        assert client.responses == []


def test_page_aggregation_retries_a_transient_llm_failure() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, _ = _create_page(session)
        session.commit()
        sleeps: list[float] = []
        summary = ContentAggregationEvaluator(
            sleep=sleeps.append,
            session_factory=_session_scope(session_factory),
        ).aggregate_pages(
            project_id=project.id,
            url_ids=[page.id],
            client=FakeClient(
                [
                    RuntimeError("Gemini request failed with 503: Unavailable"),
                    _page_response_without_pdfs(),
                ]
            ),
        )[0]

        assert summary.status == "completed"
        assert summary.retry_count == 1
        assert sleeps == [2.0]


def test_page_aggregation_completes_when_linked_pdf_snapshot_is_missing() -> None:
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
        session.commit()
        client = FakeClient([_page_response_without_pdfs()])

        summary = ContentAggregationEvaluator(
            sleep=lambda _: None,
            session_factory=_session_scope(session_factory),
        ).aggregate_pages(
            project_id=project.id,
            url_ids=[page.id],
            client=client,
        )[0]

        assert summary.status == "completed"
        assert summary.linked_pdf_count == 1
        assert summary.unavailable_pdf_count == 1
        stored = session.get(PageContentEvaluationRun, summary.evaluation_run_id)
        assert stored is not None
        assert stored.result_payload["input_completeness"]["unavailable_pdfs"][0]["reason"] == (
            "Normalized PDF snapshot is missing"
        )
        assert client.responses == []


def test_page_aggregation_closes_the_session_before_the_llm_call() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, _ = _create_page(session)
        session.commit()
        active_session_count = [0]

        def assert_running_state_is_committed_before_llm_call() -> None:
            assert active_session_count == [0]
            with session_factory() as reader:
                running = reader.scalar(
                    select(PageContentEvaluationRun)
                    .where(PageContentEvaluationRun.url_id == page.id)
                    .limit(1)
                )
                assert running is not None
                assert running.status == "running"

        summary = ContentAggregationEvaluator(
            sleep=lambda _: None,
            session_factory=_session_scope(session_factory, active_session_count),
        ).aggregate_pages(
            project_id=project.id,
            url_ids=[page.id],
            client=FakeClient(
                [_page_response_without_pdfs()],
                on_generate=assert_running_state_is_committed_before_llm_call,
            ),
        )[0]

        assert summary.status == "completed"


def test_page_aggregation_persists_each_page_when_another_page_fails() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, first_page, _ = _create_page(session, path="first")
        _, second_page, _ = _create_page(session, project=project, path="second")
        session.commit()

        summaries = ContentAggregationEvaluator(
            sleep=lambda _: None,
            session_factory=_session_scope(session_factory),
        ).aggregate_pages(
            project_id=project.id,
            url_ids=[first_page.id, second_page.id],
            client=FakeClient(
                [RuntimeError("invalid page aggregation response"), _page_response_without_pdfs()]
            ),
        )

        assert [summary.status for summary in summaries] == ["failed", "completed"]
        session.expire_all()
        failed = session.get(PageContentEvaluationRun, summaries[0].evaluation_run_id)
        completed = session.get(PageContentEvaluationRun, summaries[1].evaluation_run_id)
        assert failed is not None
        assert failed.error_message == "invalid page aggregation response"
        assert completed is not None
        assert completed.final_score == 70


def test_project_aggregation_excludes_incomplete_page_results() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, html_evaluation = _create_page(session)
        completed_page_run = PageContentEvaluationRun(
            project_id=project.id,
            url_id=page.id,
            html_evaluation_run_id=html_evaluation.id,
            pdf_evaluation_run_ids=[],
            input_hash="c" * 64,
            status="completed",
            provider="fake",
            model="fake-model",
            prompt_template="prompt",
            result_payload={"combined_page_evaluation": {"overall_score": 80}},
            final_score=80,
            summary="Completed page",
            gaps=[],
            recommendations=[],
            started_at=datetime.now(timezone.utc),
            finished_at=datetime.now(timezone.utc),
        )
        incomplete_page_run = PageContentEvaluationRun(
            project_id=project.id,
            url_id=page.id,
            html_evaluation_run_id=html_evaluation.id,
            pdf_evaluation_run_ids=[],
            input_hash="d" * 64,
            status="waiting_for_inputs",
            provider="fake",
            model="fake-model",
            prompt_template="prompt",
            result_payload={},
            final_score=None,
            summary=None,
            gaps=[],
            recommendations=[],
            error_message="Current HTML evaluation is failed",
            started_at=datetime.now(timezone.utc),
            finished_at=datetime.now(timezone.utc),
        )
        session.add_all([completed_page_run, incomplete_page_run])
        session.commit()

        summary = ContentAggregationEvaluator(
            sleep=lambda _: None,
            session_factory=_session_scope(session_factory),
        ).aggregate_project(
            project_id=project.id,
            page_evaluation_run_ids=[completed_page_run.id, incomplete_page_run.id],
            client=FakeClient([_project_response()]),
        )

        assert summary.status == "completed"
        assert summary.page_count == 1
        assert summary.unavailable_page_count == 1
        stored = session.get(ProjectContentEvaluationRun, summary.evaluation_run_id)
        assert stored is not None
        assert stored.result_payload["input_completeness"]["unavailable_pages"][0]["reason"] == (
            "Current HTML evaluation is failed"
        )


def test_project_aggregation_finalizes_without_completed_page_results() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, html_evaluation = _create_page(session)
        incomplete_page_run = PageContentEvaluationRun(
            project_id=project.id,
            url_id=page.id,
            html_evaluation_run_id=html_evaluation.id,
            pdf_evaluation_run_ids=[],
            input_hash="e" * 64,
            status="failed",
            provider="fake",
            model="fake-model",
            prompt_template="prompt",
            result_payload={},
            final_score=None,
            summary=None,
            gaps=[],
            recommendations=[],
            error_message="HTML provider retries were exhausted",
            started_at=datetime.now(timezone.utc),
            finished_at=datetime.now(timezone.utc),
        )
        session.add(incomplete_page_run)
        session.commit()

        summary = ContentAggregationEvaluator(
            sleep=lambda _: None,
            session_factory=_session_scope(session_factory),
        ).aggregate_project(
            project_id=project.id,
            page_evaluation_run_ids=[incomplete_page_run.id],
            client=FakeClient([]),
        )

        assert summary.status == "waiting_for_inputs"
        assert summary.page_count == 0
        assert summary.unavailable_page_count == 1
        stored = session.get(ProjectContentEvaluationRun, summary.evaluation_run_id)
        assert stored is not None
        assert stored.final_score is None
        assert stored.error_message == "No completed page content evaluations are available"
        assert stored.result_payload["summary_status"] == "no_completed_page_evaluations"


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
        session.commit()
        active_session_count = [0]

        def assert_running_state_is_committed_before_llm_call() -> None:
            assert active_session_count == [0]
            with session_factory() as reader:
                running = reader.scalar(select(ProjectContentEvaluationRun).limit(1))
                assert running is not None
                assert running.status == "running"

        client = FakeClient(
            [_project_response()],
            on_generate=assert_running_state_is_committed_before_llm_call,
        )
        evaluator = ContentAggregationEvaluator(
            sleep=lambda _: None,
            session_factory=_session_scope(session_factory, active_session_count),
        )

        first = evaluator.aggregate_project(
            project_id=project.id,
            page_evaluation_run_ids=[page_run.id],
            client=client,
        )
        second = evaluator.aggregate_project(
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


def test_project_aggregation_reuse_records_current_pipeline_usage() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, html_evaluation = _create_page(session)
        page_run = _completed_page_run(session, project, page, html_evaluation)
        session.commit()
        first_pipeline_run_id = uuid4()
        second_pipeline_run_id = uuid4()
        evaluator = ContentAggregationEvaluator(
            sleep=lambda _: None, session_factory=_session_scope(session_factory)
        )
        first = evaluator.aggregate_project(
            project_id=project.id,
            page_evaluation_run_ids=[page_run.id],
            client=FakeClient([_project_response()]),
            pipeline_run_id=first_pipeline_run_id,
        )
        reused = evaluator.aggregate_project(
            project_id=project.id,
            page_evaluation_run_ids=[page_run.id],
            client=FakeClient([]),
            pipeline_run_id=second_pipeline_run_id,
        )

        assert reused.reused is True
        assert reused.evaluation_run_id == first.evaluation_run_id
        stored = session.get(ProjectContentEvaluationRun, first.evaluation_run_id)
        assert stored is not None
        assert stored.pipeline_run_id == first_pipeline_run_id
        assert session.scalar(select(PipelineRunContentEvaluation).where(
            PipelineRunContentEvaluation.pipeline_run_id == second_pipeline_run_id
        )) is not None


def test_failed_project_evaluation_retries_once_then_requires_force() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, html_evaluation = _create_page(session)
        page_run = _completed_page_run(session, project, page, html_evaluation)
        session.commit()
        evaluator = ContentAggregationEvaluator(
            sleep=lambda _: None, session_factory=_session_scope(session_factory)
        )
        first = evaluator.aggregate_project(
            project_id=project.id,
            page_evaluation_run_ids=[page_run.id],
            client=FakeClient([RuntimeError("invalid response")]),
        )
        assert first.status == "failed"
        retried = evaluator.aggregate_project(
            project_id=project.id,
            page_evaluation_run_ids=[page_run.id],
            client=FakeClient([RuntimeError("invalid response")]),
        )
        assert retried.status == "failed"
        stored = session.get(ProjectContentEvaluationRun, first.evaluation_run_id)
        assert stored is not None
        assert stored.automatic_retry_count == 1

        blocked = evaluator.aggregate_project(
            project_id=project.id,
            page_evaluation_run_ids=[page_run.id],
            client=FakeClient([]),
        )
        assert blocked.status == "failed"
        forced = evaluator.aggregate_project(
            project_id=project.id,
            page_evaluation_run_ids=[page_run.id],
            client=FakeClient([_project_response()]),
            force=True,
        )
        assert forced.status == "completed"
        assert forced.evaluation_run_id == first.evaluation_run_id


def test_failed_project_evaluation_automatic_retry_can_complete() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, html_evaluation = _create_page(session)
        page_run = _completed_page_run(session, project, page, html_evaluation)
        session.commit()
        evaluator = ContentAggregationEvaluator(
            sleep=lambda _: None, session_factory=_session_scope(session_factory)
        )
        failed = evaluator.aggregate_project(
            project_id=project.id,
            page_evaluation_run_ids=[page_run.id],
            client=FakeClient([RuntimeError("invalid response")]),
        )
        completed = evaluator.aggregate_project(
            project_id=project.id,
            page_evaluation_run_ids=[page_run.id],
            client=FakeClient([_project_response()]),
        )

        assert completed.status == "completed"
        assert completed.evaluation_run_id == failed.evaluation_run_id
        assert session.get(ProjectContentEvaluationRun, failed.evaluation_run_id).automatic_retry_count == 1


def test_running_project_evaluation_is_reused_after_bounded_poll() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, html_evaluation = _create_page(session)
        page_run = _completed_page_run(session, project, page, html_evaluation)
        evaluation = _project_run(session, project, page_run, status="running", input_hash="f" * 64)
        session.add(evaluation)
        session.commit()

        def complete_after_first_poll(_: float) -> None:
            with _session_scope(session_factory)() as writer:
                writer.get(ProjectContentEvaluationRun, evaluation.id).status = "completed"

        result = ContentAggregationEvaluator(
            sleep=complete_after_first_poll,
            session_factory=_session_scope(session_factory),
            coordination_timeout_seconds=120,
            coordination_poll_seconds=0,
        )._wait_for_project_evaluation(
            _ProjectEvaluationCoordination(project.id, "f" * 64, uuid4())
        )
        assert result.reused is True
        assert result.status == "completed"


def test_running_project_evaluation_times_out_with_retryable_coordination_error() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, html_evaluation = _create_page(session)
        page_run = _completed_page_run(session, project, page, html_evaluation)
        session.add(_project_run(session, project, page_run, status="running", input_hash="b" * 64))
        session.commit()
        evaluator = ContentAggregationEvaluator(
            sleep=lambda _: None,
            session_factory=_session_scope(session_factory),
            coordination_timeout_seconds=0,
        )
        with pytest.raises(ProjectEvaluationCoordinationTimeout):
            evaluator._wait_for_project_evaluation(
                _ProjectEvaluationCoordination(project.id, "b" * 64, None)
            )


def test_running_project_evaluation_failure_is_visible_to_the_retry_policy() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, html_evaluation = _create_page(session)
        page_run = _completed_page_run(session, project, page, html_evaluation)
        evaluation = _project_run(session, project, page_run, status="running", input_hash="c" * 64)
        session.add(evaluation)
        session.commit()

        def fail_after_first_poll(_: float) -> None:
            with _session_scope(session_factory)() as writer:
                writer.get(ProjectContentEvaluationRun, evaluation.id).status = "failed"

        evaluator = ContentAggregationEvaluator(
            sleep=fail_after_first_poll,
            session_factory=_session_scope(session_factory),
            coordination_poll_seconds=0,
        )
        waited = evaluator._wait_for_project_evaluation(
            _ProjectEvaluationCoordination(project.id, "c" * 64, None)
        )
        assert waited.status == "failed"


def test_project_cache_claim_is_idempotent_without_unique_violation() -> None:
    session_factory = _session_factory()
    with session_factory() as session:
        project, page, html_evaluation = _create_page(session)
        page_run = _completed_page_run(session, project, page, html_evaluation)
        session.commit()
        values = {
            "project_id": project.id,
            "pipeline_run_id": None,
            "page_evaluation_run_ids": [str(page_run.id)],
            "input_hash": "d" * 64,
            "status": "running",
            "provider": "fake",
            "model": "fake-model",
            "prompt_template": "prompt",
            "rendered_prompt": None,
            "raw_response": None,
            "result_payload": {},
            "final_score": None,
            "summary": None,
            "gaps": [],
            "recommendations": [],
            "error_message": None,
            "started_at": datetime.now(timezone.utc),
            "finished_at": None,
            "automatic_retry_count": 0,
        }
        first, first_claimed = ProjectContentEvaluationRepository.claim(session, values)
        session.commit()
        second, second_claimed = ProjectContentEvaluationRepository.claim(session, values)

        assert first_claimed is True
        assert second_claimed is False
        assert second.id == first.id
        assert session.query(ProjectContentEvaluationRun).count() == 1


def _session_factory():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def _session_scope(session_factory, active_session_count: list[int] | None = None):
    @contextmanager
    def scope() -> Iterator:
        session = session_factory()
        if active_session_count is not None:
            active_session_count[0] += 1
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
            if active_session_count is not None:
                active_session_count[0] -= 1

    return scope


def _create_page(session, *, project=None, path="apply"):
    if project is None:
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
        url=f"https://example.edu/{path}",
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


def _completed_page_run(session, project, page, html_evaluation) -> PageContentEvaluationRun:
    page_run = PageContentEvaluationRun(
        project_id=project.id,
        url_id=page.id,
        html_evaluation_run_id=html_evaluation.id,
        pdf_evaluation_run_ids=[],
        input_hash=str(uuid4()).replace("-", ""),
        status="completed",
        provider="fake",
        model="fake-model",
        prompt_template="prompt",
        result_payload={"combined_page_evaluation": {"overall_score": 80}},
        final_score=80,
        summary="Completed page",
        gaps=[],
        recommendations=[],
        started_at=datetime.now(timezone.utc),
        finished_at=datetime.now(timezone.utc),
    )
    session.add(page_run)
    session.flush()
    return page_run


def _project_run(session, project, page_run, *, status: str, input_hash: str):
    now = datetime.now(timezone.utc)
    return ProjectContentEvaluationRun(
        project_id=project.id,
        pipeline_run_id=None,
        page_evaluation_run_ids=[str(page_run.id)],
        input_hash=input_hash,
        status=status,
        provider="fake",
        model="fake-model",
        prompt_template="prompt",
        result_payload={},
        final_score=None,
        summary=None,
        gaps=[],
        recommendations=[],
        started_at=now,
        finished_at=None,
    )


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


def _page_response_without_pdfs() -> str:
    return json.dumps(
        {
            "pdf_overview": None,
            "combined_page_evaluation": {
                "overall_score": 70,
                "summary": "The HTML evaluation is available, while linked PDFs were unavailable.",
                "html_strengths": ["Clear overview"],
                "html_gaps": ["Dates missing"],
                "pdf_contributions": [],
                "cross_content_issues": [],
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
