from __future__ import annotations

import json
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone

import packages.core.db.models  # noqa: F401
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from packages.core.db.models.Base import Base
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfContentSnapshotPage import PdfContentSnapshotPage
from packages.core.db.models.PdfDocument import PdfDocument, PdfDocumentStatus
from packages.core.db.models.PdfLlmChunk import PdfLlmChunk
from packages.core.db.models.PdfLlmChunkRun import PdfLlmChunkRun
from packages.core.db.models.PdfLlmEvaluationRun import PdfLlmEvaluationRun
from packages.core.db.models.Project import Project
from flows.llm_scoring.client import GeminiRequestError
from flows.llm_scoring.pdf_evaluator import PdfLlmEvaluator


@dataclass
class FakePdfLLMClient:
    responses: list[object]
    provider: str = "fake"
    model: str = "fake-model"

    def generate(self, prompt: str) -> str:
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        assert isinstance(response, str)
        return response


def test_evaluates_normalized_pdf_in_page_aware_chunks_and_caches_result() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project, document, snapshot = _create_pdf(session, page_count=11)
        session.commit()
        client = FakePdfLLMClient(
            responses=[
                _chunk_response(1),
                _chunk_response(6),
                _chunk_response(11),
                _aggregate_response(),
            ]
        )

        evaluator = PdfLlmEvaluator(
            sleep=lambda _: None,
            request_delay_seconds=0,
            session_factory=_committing_session_scope(session_factory),
        )
        summary = evaluator.evaluate_document(
            project_id=project.id,
            pdf_document_id=document.id,
            client=client,
        )
        session.commit()

        assert summary.status == "completed"
        assert summary.chunk_count == 3
        assert summary.processed_chunk_count == 3
        assert summary.final_score == 82
        chunks = list(session.scalars(select(PdfLlmChunk).order_by(PdfLlmChunk.sequence_number)).all())
        assert [(chunk.page_start, chunk.page_end) for chunk in chunks] == [(1, 5), (6, 10), (11, 11)]
        chunk_runs = list(session.scalars(select(PdfLlmChunkRun)).all())
        assert len(chunk_runs) == 3
        assert all(run.status == "completed" for run in chunk_runs)
        evaluation = session.scalar(select(PdfLlmEvaluationRun).limit(1))
        assert evaluation is not None
        assert evaluation.aggregation_rendered_prompt is not None
        assert evaluation.aggregation_raw_response is not None
        assert evaluation.result_payload["overall_geo_score"] == 82

        cached = evaluator.evaluate_document(
            project_id=project.id,
            pdf_document_id=document.id,
            client=client,
        )
        assert cached.evaluation_run_id == summary.evaluation_run_id
        assert client.responses == []
        assert len(list(session.scalars(select(PdfLlmEvaluationRun)).all())) == 1
        assert snapshot.extractor_version.endswith("+normalize-v1")

        client.responses = [_chunk_response(1), _chunk_response(6), _chunk_response(11), _aggregate_response()]
        forced = evaluator.evaluate_document(
            project_id=project.id,
            pdf_document_id=document.id,
            client=client,
            force=True,
        )
        assert forced.evaluation_run_id != summary.evaluation_run_id
        assert len(list(session.scalars(select(PdfLlmEvaluationRun)).all())) == 2


def test_failed_chunk_creates_partial_evaluation_and_keeps_other_chunks() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project, document, _ = _create_pdf(session, page_count=6)
        session.commit()
        client = FakePdfLLMClient(
            responses=[
                _chunk_response(1),
                "not JSON",
                "not JSON",
                "not JSON",
                _aggregate_response(),
            ]
        )

        summary = PdfLlmEvaluator(
            sleep=lambda _: None,
            request_delay_seconds=0,
            session_factory=_committing_session_scope(session_factory),
        ).evaluate_document(
            project_id=project.id,
            pdf_document_id=document.id,
            client=client,
        )

        assert summary.status == "partial"
        assert summary.processed_chunk_count == 1
        assert summary.chunk_count == 2
        assert len(list(session.scalars(select(PdfLlmChunkRun).where(PdfLlmChunkRun.status == "failed")).all())) == 1


def test_resumes_failed_chunks_after_backoff_without_resending_completed_chunks() -> None:
    session_factory = _build_session_factory()
    sleeps: list[float] = []
    with session_factory() as session:
        project, document, _ = _create_pdf(session, page_count=6)
        session.commit()
        client = FakePdfLLMClient(
            responses=[
                _chunk_response(1),
                RuntimeError("Gemini request failed with 429: Too Many Requests"),
                RuntimeError("Gemini request failed with 429: Too Many Requests"),
                RuntimeError("Gemini request failed with 429: Too Many Requests"),
            ]
        )
        evaluator = PdfLlmEvaluator(
            sleep=sleeps.append,
            request_delay_seconds=2,
            session_factory=_committing_session_scope(session_factory),
        )

        first = evaluator.evaluate_document(
            project_id=project.id,
            pdf_document_id=document.id,
            client=client,
        )
        assert first.status == "partial"
        assert first.processed_chunk_count == 1
        assert sleeps == [2, 2, 10]

        client.responses = [_chunk_response(6), _aggregate_response()]
        resumed = evaluator.evaluate_document(
            project_id=project.id,
            pdf_document_id=document.id,
            client=client,
        )

        assert resumed.status == "completed"
        assert resumed.reused_chunk_count == 1
        assert resumed.retried_chunk_count == 1
        assert resumed.processed_chunk_count == 2
        assert len(list(session.scalars(select(PdfLlmEvaluationRun)).all())) == 1
        assert len(list(session.scalars(select(PdfLlmChunkRun)).all())) == 2


def test_aggregate_resumes_without_resending_completed_chunks() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project, document, _ = _create_pdf(session, page_count=1)
        session.commit()
        client = FakePdfLLMClient(
            responses=[
                _chunk_response(1),
                RuntimeError("Gemini request failed with 429: Too Many Requests"),
                RuntimeError("Gemini request failed with 429: Too Many Requests"),
                RuntimeError("Gemini request failed with 429: Too Many Requests"),
            ]
        )
        evaluator = PdfLlmEvaluator(
            sleep=lambda _: None,
            request_delay_seconds=0,
            session_factory=_committing_session_scope(session_factory),
        )
        first = evaluator.evaluate_document(
            project_id=project.id,
            pdf_document_id=document.id,
            client=client,
        )
        assert first.status == "partial"
        assert first.aggregate_status == "failed"

        client.responses = [_aggregate_response()]
        resumed = evaluator.evaluate_document(
            project_id=project.id,
            pdf_document_id=document.id,
            client=client,
        )
        assert resumed.status == "completed"
        assert resumed.reused_chunk_count == 1
        assert resumed.retried_chunk_count == 0
        assert len(list(session.scalars(select(PdfLlmChunkRun)).all())) == 1


def test_permanent_http_error_is_not_retried() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project, document, _ = _create_pdf(session, page_count=1)
        session.commit()
        client = FakePdfLLMClient([RuntimeError("Gemini request failed with 400: Bad Request")])

        result = PdfLlmEvaluator(
            sleep=lambda _: None,
            request_delay_seconds=0,
            session_factory=_committing_session_scope(session_factory),
        ).evaluate_document(
            project_id=project.id,
            pdf_document_id=document.id,
            client=client,
        )

        assert result.status == "failed"
        run = session.scalar(select(PdfLlmChunkRun).limit(1))
        assert run is not None
        assert run.retry_count == 0


def test_daily_quota_error_is_not_retried_and_halts_remaining_chunks() -> None:
    session_factory = _build_session_factory()
    sleeps: list[float] = []
    with session_factory() as session:
        project, document, _ = _create_pdf(session, page_count=6)
        session.commit()
        quota_error = GeminiRequestError(
            429,
            "Too Many Requests",
            "Request limit per model per day for a project in the free tier",
        )
        client = FakePdfLLMClient([quota_error])

        result = PdfLlmEvaluator(
            sleep=sleeps.append,
            request_delay_seconds=0,
            session_factory=_committing_session_scope(session_factory),
        ).evaluate_document(
            project_id=project.id,
            pdf_document_id=document.id,
            client=client,
        )

        assert result.status == "failed"
        assert result.provider_halted is True
        assert result.chunk_count == 2
        assert result.failed_chunk_count == 1
        assert result.retry_count == 0
        assert len(list(session.scalars(select(PdfLlmChunkRun)).all())) == 1
        assert client.responses == []
        assert sleeps == []


def test_provider_requests_run_without_an_open_evaluator_session() -> None:
    session_factory = _build_session_factory()
    with session_factory() as session:
        project, document, _ = _create_pdf(session, page_count=1)
        session.commit()
        active_evaluator_sessions: list[object] = []

        @dataclass
        class TransactionCheckingClient:
            responses: list[str]
            provider: str = "fake"
            model: str = "fake-model"

            def generate(self, prompt: str) -> str:
                assert active_evaluator_sessions == []
                return self.responses.pop(0)

        client = TransactionCheckingClient([_chunk_response(1), _aggregate_response()])
        summary = PdfLlmEvaluator(
            sleep=lambda _: None,
            request_delay_seconds=0,
            session_factory=_committing_session_scope(session_factory, active_evaluator_sessions),
        ).evaluate_document(
            project_id=project.id,
            pdf_document_id=document.id,
            client=client,
        )

        assert summary.status == "completed"


def _build_session_factory():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def _committing_session_scope(session_factory, active_sessions: list[object] | None = None):
    @contextmanager
    def scope():
        session = session_factory()
        if active_sessions is not None:
            active_sessions.append(session)
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            if active_sessions is not None:
                active_sessions.remove(session)
            session.close()

    return scope


def _create_pdf(session, *, page_count: int):
    project = Project(
        name="PDF project",
        domain="example.edu",
        base_url="https://example.edu",
        website_url="https://example.edu",
    )
    session.add(project)
    session.flush()
    document = PdfDocument(project_id=project.id, pdf_url="https://example.edu/rules.pdf", status=PdfDocumentStatus.PARSED)
    session.add(document)
    session.flush()
    snapshot = PdfContentSnapshot(
        pdf_document_id=document.id,
        content_hash="a" * 64,
        markdown_content="# Rules",
        text_content="Rules",
        title="University rules",
        file_name="rules.pdf",
        pdf_type="native",
        page_count=page_count,
        confidence=0.9,
        pages_needing_ocr=[],
        pages_ocr_processed=[],
        pages_with_tables=[3],
        pages_with_columns=[],
        is_complex_layout=False,
        has_encoding_issues=False,
        final_url=document.pdf_url,
        status_code=200,
        content_type="application/pdf",
        content_length=1234,
        extractor_version="pdf-inspector-native-v1+normalize-v1",
        is_complete=True,
        fetched_at=datetime.now(timezone.utc),
    )
    session.add(snapshot)
    session.flush()
    session.add_all(
        PdfContentSnapshotPage(
            pdf_content_snapshot_id=snapshot.id,
            page_number=number,
            source="native",
            raw_markdown=f"# Page {number}\n\nThe regulation for page {number}.",
            normalized_markdown=f"# Page {number}\n\nThe regulation for page {number}.",
            text_content=f"The regulation for page {number}.",
            ocr_confidence=None,
            has_table=number == 3,
            has_columns=False,
            normalization_warnings=[],
        )
        for number in range(1, page_count + 1)
    )
    session.flush()
    return project, document, snapshot


def _chunk_response(page: int) -> str:
    return json.dumps(
        {
            "summary": f"Page {page} summary",
            "topics": ["regulations"],
            "direct_answerability_score": 80,
            "specificity_score": 80,
            "citation_readiness_score": 80,
            "structure_quality_score": 80,
            "evidence": [],
            "gaps": [],
            "extraction_warnings": [],
            "recommendations": [],
        }
    )


def _aggregate_response() -> str:
    return json.dumps(
        {
            "executive_summary": "A complete regulation document.",
            "overall_geo_score": 82,
            "score_rationale": "Detailed and structured.",
            "strongest_topics": ["regulations"],
            "key_information_available": ["rules"],
            "critical_gaps": [],
            "source_quality_issues": [],
            "extraction_quality_issues": [],
            "recommendations": [],
            "coverage": {"processed_page_ranges": ["1-5"], "unprocessed_page_ranges": [], "confidence": "high"},
        }
    )
