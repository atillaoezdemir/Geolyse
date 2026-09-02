from __future__ import annotations

import os
import json
import threading
import time
from dataclasses import dataclass
from decimal import Decimal
from typing import ClassVar, Protocol

import requests
from requests import HTTPError
from requests.exceptions import ConnectionError as RequestsConnectionError
from requests.exceptions import Timeout as RequestsTimeout


class LLMConfigurationError(RuntimeError):
    """Raised when an LLM provider cannot run because required configuration is missing."""


class GeminiRequestError(RuntimeError):
    """A sanitized Gemini HTTP failure with enough metadata for retry decisions."""

    def __init__(self, status_code: int, reason: str, details: str) -> None:
        message = f"Gemini request failed with {status_code}: {reason}"
        if details:
            message = f"{message}; {details}"
        super().__init__(message)
        self.status_code = status_code
        self.details = details

    @property
    def is_daily_quota_exhausted(self) -> bool:
        normalized = self.details.lower().replace("_", " ")
        return any(
            marker in normalized
            for marker in (
                "per day",
                "perday",
                "requests per day",
                "free tier requests",
            )
        )


def should_halt_provider(exc: Exception) -> bool:
    """Return whether later calls in the same batch would only amplify a provider failure."""

    if isinstance(
        exc,
        (GeminiRequestError, RequestsConnectionError, RequestsTimeout, TimeoutError, ConnectionError),
    ):
        return True
    message = str(exc).lower()
    return any(
        marker in message
        for marker in (
            "429",
            "timed out",
            "timeout",
            "connection reset",
            "connection aborted",
            "connection error",
        )
    )


def is_retryable_provider_error(exc: Exception) -> bool:
    """Classify short-lived provider failures without retrying exhausted daily quota."""

    if isinstance(exc, GeminiRequestError):
        if exc.is_daily_quota_exhausted:
            return False
        return exc.status_code == 429 or exc.status_code >= 500
    if isinstance(
        exc,
        (RequestsConnectionError, RequestsTimeout, TimeoutError, ConnectionError),
    ):
        return True
    message = str(exc).lower()
    return any(
        marker in message
        for marker in (
            "429",
            "500",
            "502",
            "503",
            "504",
            "timed out",
            "timeout",
            "connection reset",
            "connection aborted",
            "connection error",
        )
    )


class LLMClient(Protocol):
    @property
    def provider(self) -> str:
        pass

    @property
    def model(self) -> str:
        pass

    def generate(self, prompt: str) -> str:
        pass


@dataclass(frozen=True)
class LLMGeneration:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0
    thinking_tokens: int = 0
    total_tokens: int = 0
    estimated_cost: Decimal | None = None
    cost_currency: str | None = None


@dataclass
class GeminiClient:
    api_key: str | None = None
    model_name: str | None = None
    timeout_seconds: float | None = None
    min_request_interval_seconds: float | None = None

    _request_lock: ClassVar[threading.Lock] = threading.Lock()
    _last_request_started_at: ClassVar[float | None] = None

    @property
    def provider(self) -> str:
        return "gemini"

    @property
    def model(self) -> str:
        if self.model_name is None:
            raise RuntimeError("GEMINI_MODEL is not configured")
        return self.model_name

    def __post_init__(self) -> None:
        self.api_key = self.api_key or os.getenv("GEMINI_API_KEY")
        self.model_name = self.model_name or os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
        self.timeout_seconds = self.timeout_seconds or float(
            os.getenv("GEMINI_TIMEOUT_SECONDS", "30")
        )
        if self.min_request_interval_seconds is None:
            self.min_request_interval_seconds = float(
                os.getenv("GEMINI_MIN_REQUEST_INTERVAL_SECONDS", "6")
            )
        if not self.api_key:
            raise LLMConfigurationError("GEMINI_API_KEY is not configured")

    def generate(self, prompt: str) -> str:
        return self.generate_with_usage(prompt).text

    def generate_with_usage(
        self,
        prompt: str,
        generation_config: dict[str, object] | None = None,
    ) -> LLMGeneration:
        self._wait_for_rate_limit()
        endpoint = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        response = requests.post(
            endpoint,
            params={"key": self.api_key},
            json={
                "contents": [{"parts": [{"text": prompt}]}],
                **({"generationConfig": generation_config} if generation_config else {}),
            },
            timeout=self.timeout_seconds,
        )
        try:
            response.raise_for_status()
        except HTTPError as exc:
            status_code = response.status_code
            reason = response.reason or "HTTP error"
            raise GeminiRequestError(
                status_code=status_code,
                reason=reason,
                details=_safe_error_details(response),
            ) from exc
        payload = response.json()
        candidates = payload.get("candidates") or []
        if not candidates:
            raise RuntimeError("Gemini returned no candidates")
        parts = candidates[0].get("content", {}).get("parts") or []
        text = "".join(part.get("text", "") for part in parts)
        if not text.strip():
            raise RuntimeError("Gemini returned an empty text response")
        usage = payload.get("usageMetadata") or {}
        input_tokens = int(usage.get("promptTokenCount") or 0)
        output_tokens = int(usage.get("candidatesTokenCount") or 0)
        thinking_tokens = int(usage.get("thoughtsTokenCount") or 0)
        total_tokens = int(usage.get("totalTokenCount") or input_tokens + output_tokens)
        return LLMGeneration(
            text=text.strip(),
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
            thinking_tokens=thinking_tokens,
            estimated_cost=_estimated_cost(input_tokens, output_tokens + thinking_tokens),
            cost_currency="USD",
        )

    def _wait_for_rate_limit(self) -> None:
        interval = max(0.0, self.min_request_interval_seconds or 0.0)
        if interval == 0:
            return
        with self._request_lock:
            now = time.monotonic()
            last_started = self.__class__._last_request_started_at
            if last_started is not None:
                remaining = interval - (now - last_started)
                if remaining > 0:
                    time.sleep(remaining)
            self.__class__._last_request_started_at = time.monotonic()


def _safe_error_details(response: requests.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        return ""
    error = payload.get("error") if isinstance(payload, dict) else None
    if not isinstance(error, dict):
        return ""
    details: dict[str, object] = {}
    if isinstance(error.get("status"), str):
        details["status"] = error["status"]
    if isinstance(error.get("message"), str):
        details["message"] = error["message"]
    raw_details = error.get("details")
    if isinstance(raw_details, list):
        details["details"] = raw_details
    return json.dumps(details, ensure_ascii=False)[:1000]


def _estimated_cost(input_tokens: int, output_tokens: int) -> Decimal:
    input_rate = Decimal(os.getenv("GEMINI_INPUT_USD_PER_MILLION_TOKENS", "0"))
    output_rate = Decimal(os.getenv("GEMINI_OUTPUT_USD_PER_MILLION_TOKENS", "0"))
    million = Decimal(1_000_000)
    return (Decimal(input_tokens) * input_rate + Decimal(output_tokens) * output_rate) / million
