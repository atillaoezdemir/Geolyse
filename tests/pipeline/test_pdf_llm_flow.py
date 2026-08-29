from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID, uuid4

from flows.llm_scoring import pdf_llm


@dataclass
class _ImmediateResult:
    value: object
    events: list[tuple[str, UUID]]
    pdf_document_id: UUID

    def result(self) -> object:
        self.events.append(("result", self.pdf_document_id))
        return self.value


class _SelectTask:
    def __init__(self, document_ids: list[UUID], events: list[tuple[str, UUID]]) -> None:
        self.document_ids = document_ids
        self.events = events

    def submit(self, **_: object) -> _ImmediateResult:
        return _ImmediateResult(self.document_ids, self.events, UUID(int=0))


class _EvaluateTask:
    def __init__(self, results: dict[UUID, dict[str, object]], events: list[tuple[str, UUID]]) -> None:
        self.results = results
        self.events = events

    def submit(self, *, pdf_document_id: UUID, **_: object) -> _ImmediateResult:
        self.events.append(("submit", pdf_document_id))
        return _ImmediateResult(self.results[pdf_document_id], self.events, pdf_document_id)


def test_project_pdf_llm_flow_submits_document_tasks_in_bounded_batches(mocker) -> None:
    document_ids = [uuid4(), uuid4(), uuid4()]
    events: list[tuple[str, UUID]] = []
    results: dict[UUID, dict[str, object]] = {
        document_id: {
            "pdf_document_id": str(document_id),
            "status": "completed",
            "retry_count": 0,
            "provider": "fake",
            "model": "fake-model",
        }
        for document_id in document_ids
    }
    mocker.patch.object(pdf_llm, "GeminiClient", return_value=object())
    mocker.patch.object(pdf_llm, "get_run_logger", return_value=mocker.Mock())
    mocker.patch.object(pdf_llm, "select_eligible_pdf_documents_task", _SelectTask(document_ids, events))
    mocker.patch.object(pdf_llm, "evaluate_pdf_document_task", _EvaluateTask(results, events))

    metrics = pdf_llm.project_pdf_geo_evaluation_flow.fn(
        project_id=uuid4(),
        url_ids=[uuid4()],
        pdf_batch_size=2,
    )

    assert events == [
        ("result", UUID(int=0)),
        ("submit", document_ids[0]),
        ("submit", document_ids[1]),
        ("result", document_ids[0]),
        ("result", document_ids[1]),
        ("submit", document_ids[2]),
        ("result", document_ids[2]),
    ]
    assert metrics["completed_pdf_count"] == 3
    assert metrics["document_metrics"] == [results[document_id] for document_id in document_ids]


def test_project_pdf_llm_flow_halts_after_provider_failure(mocker) -> None:
    document_ids = [uuid4(), uuid4(), uuid4()]
    events: list[tuple[str, UUID]] = []
    results: dict[UUID, dict[str, object]] = {
        document_ids[0]: {
            "pdf_document_id": str(document_ids[0]),
            "status": "failed",
            "provider_halted": True,
        },
        document_ids[1]: {"pdf_document_id": str(document_ids[1]), "status": "completed"},
        document_ids[2]: {"pdf_document_id": str(document_ids[2]), "status": "completed"},
    }
    mocker.patch.object(pdf_llm, "GeminiClient", return_value=object())
    mocker.patch.object(pdf_llm, "get_run_logger", return_value=mocker.Mock())
    mocker.patch.object(pdf_llm, "select_eligible_pdf_documents_task", _SelectTask(document_ids, events))
    mocker.patch.object(pdf_llm, "evaluate_pdf_document_task", _EvaluateTask(results, events))

    metrics = pdf_llm.project_pdf_geo_evaluation_flow.fn(
        project_id=uuid4(),
        url_ids=[uuid4()],
        pdf_batch_size=1,
    )

    assert [event for event in events if event[0] == "submit"] == [("submit", document_ids[0])]
    assert metrics["failed_pdf_count"] == 1
    assert metrics["waiting_pdf_count"] == 2
    document_metrics = metrics["document_metrics"]
    assert isinstance(document_metrics, list)
    assert [item["status"] for item in document_metrics] == ["failed", "waiting_for_inputs", "waiting_for_inputs"]
