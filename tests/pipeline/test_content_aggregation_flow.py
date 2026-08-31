from __future__ import annotations

import asyncio
from contextlib import nullcontext
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from flows.geolyse_pipeline_flow import _coerce_metrics
from flows.llm_scoring.content_aggregation import PageAggregationSummary
from flows.llm_scoring.content_aggregation_flow import (
    _resolve_page_aggregation_batch_size,
    aggregate_single_page_content_task,
    page_content_aggregation_flow,
)
from packages.core.pipeline_runs import PipelineStageName


@dataclass
class _Future:
    value: dict[str, object]
    events: list[tuple[str, UUID]]
    url_id: UUID

    def result(self) -> dict[str, object]:
        self.events.append(("result", self.url_id))
        return self.value


def test_page_aggregation_submits_bounded_batches_with_project_tag(mocker) -> None:
    project_id = uuid4()
    url_ids = [uuid4() for _ in range(7)]
    events: list[tuple[str, UUID]] = []
    submitted_tags: list[str] = []

    def submit(**kwargs):
        url_id = kwargs["url_id"]
        assert isinstance(url_id, UUID)
        events.append(("submit", url_id))
        return _Future(
            value={"url_id": str(url_id), "status": "completed", "provider": "fake"},
            events=events,
            url_id=url_id,
        )

    def project_tags(tag: str):
        submitted_tags.append(tag)
        return nullcontext()

    task = mocker.patch("flows.llm_scoring.content_aggregation_flow.aggregate_single_page_content_task")
    task.submit.side_effect = submit
    mocker.patch("flows.llm_scoring.content_aggregation_flow.GeminiClient", return_value=mocker.Mock())
    mocker.patch("flows.llm_scoring.content_aggregation_flow.get_run_logger", return_value=mocker.Mock())
    mocker.patch(
        "flows.llm_scoring.content_aggregation_flow.tags",
        side_effect=project_tags,
    )

    result = asyncio.run(
        page_content_aggregation_flow.fn(
            project_id=project_id,
            url_ids=url_ids,
            page_aggregation_batch_size=5,
        )
    )

    assert isinstance(result, list)
    assert events[:10] == [
        *(("submit", url_id) for url_id in url_ids[:5]),
        *(("result", url_id) for url_id in url_ids[:5]),
    ]
    assert events[10:] == [
        *(("submit", url_id) for url_id in url_ids[5:]),
        *(("result", url_id) for url_id in url_ids[5:]),
    ]
    assert submitted_tags == [f"project:{project_id}", f"project:{project_id}"]


def test_page_aggregation_stops_future_batches_after_provider_halt(mocker) -> None:
    project_id = uuid4()
    url_ids = [uuid4() for _ in range(5)]
    submitted_url_ids: list[UUID] = []

    def submit(**kwargs):
        url_id = kwargs["url_id"]
        assert isinstance(url_id, UUID)
        submitted_url_ids.append(url_id)
        return _Future(
            value={
                "url_id": str(url_id),
                "status": "failed",
                "provider_halted": url_id == url_ids[0],
            },
            events=[],
            url_id=url_id,
        )

    task = mocker.patch("flows.llm_scoring.content_aggregation_flow.aggregate_single_page_content_task")
    task.submit.side_effect = submit
    mocker.patch("flows.llm_scoring.content_aggregation_flow.GeminiClient", return_value=mocker.Mock())
    mocker.patch("flows.llm_scoring.content_aggregation_flow.get_run_logger", return_value=mocker.Mock())
    mocker.patch("flows.llm_scoring.content_aggregation_flow.tags", return_value=nullcontext())

    result = asyncio.run(
        page_content_aggregation_flow.fn(
            project_id=project_id,
            url_ids=url_ids,
            page_aggregation_batch_size=2,
        )
    )

    assert submitted_url_ids == url_ids[:2]
    assert isinstance(result, list)
    assert [item["status"] for item in result] == [
        "failed",
        "failed",
        "waiting_for_inputs",
        "waiting_for_inputs",
        "waiting_for_inputs",
    ]


def test_single_page_task_returns_prefect_provenance(mocker) -> None:
    project_id = uuid4()
    url_id = uuid4()
    evaluation_id = uuid4()
    client = mocker.Mock(provider="gemini", model="test-model")
    summary = PageAggregationSummary(
        evaluation_run_id=evaluation_id,
        url_id=url_id,
        status="completed",
        reused=False,
        linked_pdf_count=2,
        unavailable_pdf_count=0,
        input_tokens=10,
        output_tokens=5,
        total_tokens=15,
        estimated_cost=Decimal("0.001"),
        provider="gemini",
        model="test-model",
        retry_count=1,
        provider_halted=False,
    )
    evaluator = mocker.Mock()
    evaluator.aggregate_pages.return_value = [summary]
    mocker.patch("flows.llm_scoring.content_aggregation_flow.get_run_logger", return_value=mocker.Mock())
    mocker.patch("flows.llm_scoring.content_aggregation_flow.GeminiClient", return_value=client)
    mocker.patch("flows.llm_scoring.content_aggregation_flow.ContentAggregationEvaluator", return_value=evaluator)
    mocker.patch(
        "flows.llm_scoring.content_aggregation_flow._prefect_provenance",
        return_value={"prefect_flow_run_id": "flow-1", "prefect_task_run_id": "task-1"},
    )

    result = aggregate_single_page_content_task.fn(project_id=project_id, url_id=url_id)

    assert result["evaluation_run_id"] == str(evaluation_id)
    assert result["url_id"] == str(url_id)
    assert result["prefect_flow_run_id"] == "flow-1"
    assert result["prefect_task_run_id"] == "task-1"
    assert result["linked_pdf_count"] == 2

    metrics = _coerce_metrics([result], PipelineStageName.PAGE_CONTENT_AGGREGATION)
    assert metrics["page_metrics"] == [result]


def test_page_aggregation_batch_size_uses_environment_default(monkeypatch) -> None:
    monkeypatch.setenv("PAGE_AGGREGATION_BATCH_SIZE", "3")
    assert _resolve_page_aggregation_batch_size(None) == 3

    with pytest.raises(ValueError, match="page_aggregation_batch_size"):
        _resolve_page_aggregation_batch_size(0)
