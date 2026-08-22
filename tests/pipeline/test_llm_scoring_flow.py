from __future__ import annotations

from uuid import uuid4

from flows.llm_scoring.llm_scoring import evaluate_project_pages_task


def test_missing_gemini_api_key_returns_skipped_result(monkeypatch, mocker) -> None:
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    logger = mocker.Mock()
    mocker.patch("flows.llm_scoring.llm_scoring.get_run_logger", return_value=logger)

    result = evaluate_project_pages_task.fn(project_id=uuid4())

    assert result == {
        "skipped": True,
        "skip_reason": "GEMINI_API_KEY is not configured",
        "page_count": 0,
        "provider": "gemini",
    }
    logger.warning.assert_called_once()
