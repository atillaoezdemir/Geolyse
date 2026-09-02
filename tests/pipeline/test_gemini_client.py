from __future__ import annotations

from requests import HTTPError

from flows.llm_scoring.client import GeminiClient, GeminiRequestError


def test_gemini_client_uses_configured_timeout_and_returns_usage(mocker) -> None:
    response = mocker.Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = {
        "candidates": [{"content": {"parts": [{"text": "ok"}]}}],
        "usageMetadata": {
            "promptTokenCount": 10,
            "candidatesTokenCount": 4,
            "thoughtsTokenCount": 7,
            "totalTokenCount": 14,
        },
    }
    post = mocker.patch("flows.llm_scoring.client.requests.post", return_value=response)
    client = GeminiClient(
        api_key="test-key",
        model_name="test-model",
        timeout_seconds=12,
        min_request_interval_seconds=0,
    )

    generation = client.generate_with_usage("prompt")

    assert generation.text == "ok"
    assert generation.total_tokens == 14
    assert generation.thinking_tokens == 7
    assert generation.estimated_cost is not None
    assert post.call_args.kwargs["timeout"] == 12


def test_gemini_client_exposes_daily_quota_details_without_api_key(mocker) -> None:
    response = mocker.Mock()
    response.status_code = 429
    response.reason = "Too Many Requests"
    response.raise_for_status.side_effect = HTTPError(response=response)
    response.json.return_value = {
        "error": {
            "status": "RESOURCE_EXHAUSTED",
            "message": "Request limit per model per day for a project in the free tier",
        }
    }
    mocker.patch("flows.llm_scoring.client.requests.post", return_value=response)
    client = GeminiClient(
        api_key="secret-key",
        model_name="test-model",
        timeout_seconds=12,
        min_request_interval_seconds=0,
    )

    try:
        client.generate_with_usage("prompt")
    except GeminiRequestError as exc:
        assert exc.status_code == 429
        assert exc.is_daily_quota_exhausted is True
        assert "secret-key" not in str(exc)
        assert "RESOURCE_EXHAUSTED" in str(exc)
    else:
        raise AssertionError("Expected GeminiRequestError")
