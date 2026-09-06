from __future__ import annotations

import asyncio
from contextlib import nullcontext
from dataclasses import dataclass
from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from flows.geolyse_pipeline_flow import _coerce_metrics
from flows.llm_scoring.evaluator import EvaluationSummary
from flows.llm_scoring.llm_scoring import (
    _resolve_html_llm_page_batch_size,
    discover_html_pages_for_llm_task,
    evaluate_single_html_page_task,
    page_level_geo_evaluation_flow,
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


def test_missing_gemini_api_key_returns_skipped_result(monkeypatch, mocker) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    logger = mocker.Mock()
    mocker.patch("flows.llm_scoring.llm_scoring.get_run_logger", return_value=logger)

    result = asyncio.run(page_level_geo_evaluation_flow.fn(project_id=uuid4()))

    assert result == {
        "skipped": True,
        "skip_reason": "GEMINI_API_KEY is not configured",
        "page_count": 0,
        "provider": "gemini",
    }
    logger.warning.assert_called_once()


def test_html_llm_submits_bounded_batches_with_project_tag(mocker) -> None:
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

    task = mocker.patch("flows.llm_scoring.llm_scoring.evaluate_single_html_page_task")
    task.submit.side_effect = submit
    mocker.patch("flows.llm_scoring.llm_scoring.discover_html_pages_for_llm_task", return_value=url_ids)
    mocker.patch("flows.llm_scoring.llm_scoring.GeminiClient", return_value=mocker.Mock())
    mocker.patch("flows.llm_scoring.llm_scoring.get_run_logger", return_value=mocker.Mock())
    mocker.patch("flows.llm_scoring.llm_scoring.tags", side_effect=project_tags)

    result = asyncio.run(
        page_level_geo_evaluation_flow.fn(
            project_id=project_id,
            html_llm_page_batch_size=5,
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
    assert submitted_tags == [
        f"project:{project_id}",
        f"project:{project_id}",
        f"project:{project_id}",
    ]


def test_html_llm_provider_halt_stops_future_batches(mocker) -> None:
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

    task = mocker.patch("flows.llm_scoring.llm_scoring.evaluate_single_html_page_task")
    task.submit.side_effect = submit
    mocker.patch("flows.llm_scoring.llm_scoring.discover_html_pages_for_llm_task", return_value=url_ids)
    mocker.patch("flows.llm_scoring.llm_scoring.GeminiClient", return_value=mocker.Mock())
    mocker.patch("flows.llm_scoring.llm_scoring.get_run_logger", return_value=mocker.Mock())
    mocker.patch("flows.llm_scoring.llm_scoring.tags", return_value=nullcontext())

    result = asyncio.run(
        page_level_geo_evaluation_flow.fn(
            project_id=project_id,
            html_llm_page_batch_size=2,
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


def test_discovery_task_uses_html_evaluator_scope(mocker) -> None:
    project_id = uuid4()
    url_ids = [uuid4(), uuid4()]
    evaluator = mocker.Mock()
    evaluator.discover_page_ids.return_value = url_ids
    mocker.patch("flows.llm_scoring.llm_scoring.HtmlPageEvaluator", return_value=evaluator)

    result = discover_html_pages_for_llm_task.fn(
        project_id=project_id,
        limit=7,
        force=True,
        url_ids=url_ids,
    )

    assert result == url_ids
    evaluator.discover_page_ids.assert_called_once_with(
        project_id=project_id,
        limit=7,
        force=True,
        url_ids=url_ids,
        provider="gemini",
        model="gemini-3.1-flash-lite",
    )


def test_single_page_task_returns_prefect_provenance_and_stage_metrics(mocker) -> None:
    project_id = uuid4()
    url_id = uuid4()
    summary = EvaluationSummary(
        evaluation_run_id=uuid4(),
        url_id=url_id,
        status="completed",
        final_score=None,
        scored_criteria=2,
        provider="fake",
        model="fake-model",
        input_tokens=10,
        output_tokens=5,
        total_tokens=15,
        estimated_cost=Decimal("0.001"),
        provider_halted=False,
    )
    client = mocker.Mock(provider="gemini", model="test-model")
    evaluator = mocker.Mock()
    evaluator.evaluate_page.return_value = summary
    mocker.patch("flows.llm_scoring.llm_scoring.get_run_logger", return_value=mocker.Mock())
    mocker.patch("flows.llm_scoring.llm_scoring.GeminiClient", return_value=client)
    mocker.patch("flows.llm_scoring.llm_scoring.HtmlPageEvaluator", return_value=evaluator)
    mocker.patch(
        "flows.llm_scoring.llm_scoring._prefect_provenance",
        return_value={"prefect_flow_run_id": "flow-1", "prefect_task_run_id": "task-1"},
    )

    result = evaluate_single_html_page_task.fn(project_id=project_id, url_id=url_id)

    assert result["evaluation_run_id"] == str(summary.evaluation_run_id)
    assert result["url_id"] == str(url_id)
    assert result["prefect_flow_run_id"] == "flow-1"
    assert result["prefect_task_run_id"] == "task-1"
    metrics = _coerce_metrics([result], PipelineStageName.LLM_EVALUATION)
    assert metrics["selected_page_count"] == 1
    assert metrics["attempted_page_count"] == 1
    assert metrics["page_metrics"] == [result]


def test_single_page_task_returns_an_isolated_failure_result(mocker) -> None:
    project_id = uuid4()
    url_id = uuid4()
    client = mocker.Mock(provider="gemini", model="test-model")
    evaluator = mocker.Mock()
    evaluator.evaluate_page.side_effect = ValueError("page evaluation failed")
    mocker.patch("flows.llm_scoring.llm_scoring.get_run_logger", return_value=mocker.Mock())
    mocker.patch("flows.llm_scoring.llm_scoring.GeminiClient", return_value=client)
    mocker.patch("flows.llm_scoring.llm_scoring.HtmlPageEvaluator", return_value=evaluator)
    mocker.patch(
        "flows.llm_scoring.llm_scoring._prefect_provenance",
        return_value={"prefect_flow_run_id": "flow-1", "prefect_task_run_id": "task-1"},
    )

    result = evaluate_single_html_page_task.fn(project_id=project_id, url_id=url_id)

    assert result == {
        "url_id": str(url_id),
        "status": "failed",
        "error": "page evaluation failed",
        "provider": "gemini",
        "model": "test-model",
        "provider_halted": False,
        "prefect_flow_run_id": "flow-1",
        "prefect_task_run_id": "task-1",
    }


def test_html_llm_batch_size_uses_environment_default(monkeypatch) -> None:
    monkeypatch.setenv("HTML_LLM_PAGE_BATCH_SIZE", "3")
    assert _resolve_html_llm_page_batch_size(None) == 3

    with pytest.raises(ValueError, match="html_llm_page_batch_size"):
        _resolve_html_llm_page_batch_size(0)
