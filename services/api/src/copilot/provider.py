from __future__ import annotations

import os
import json
import threading
from dataclasses import dataclass
from decimal import Decimal
from typing import Any

import requests


class CopilotProviderError(RuntimeError):
    pass


@dataclass(frozen=True)
class CopilotGeneration:
    text: str
    model: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    estimated_cost: Decimal | None
    cost_currency: str | None


class GeminiCopilotProvider:
    _semaphore_lock = threading.Lock()
    _semaphore: threading.BoundedSemaphore | None = None
    _semaphore_limit: int | None = None

    def __init__(self) -> None:
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")
        self.timeout = float(os.getenv("GEMINI_TIMEOUT_SECONDS", "30"))

    @property
    def configured(self) -> bool:
        return bool(self.api_key)

    def generate(self, prompt: str, max_output_tokens: int) -> CopilotGeneration:
        if not self.configured:
            raise CopilotProviderError("Gemini is not configured")
        payload = self._request(prompt, max_output_tokens)
        candidates = payload.get("candidates") or []
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        text = "".join(str(part.get("text", "")) for part in parts).strip()
        if not text:
            raise CopilotProviderError("Gemini returned an empty response")
        usage = payload.get("usageMetadata") or {}
        input_tokens = int(usage.get("promptTokenCount") or 0)
        output_tokens = int(usage.get("candidatesTokenCount") or 0)
        total_tokens = int(usage.get("totalTokenCount") or input_tokens + output_tokens)
        input_rate = Decimal(os.getenv("GEMINI_INPUT_USD_PER_MILLION_TOKENS", "0"))
        output_rate = Decimal(os.getenv("GEMINI_OUTPUT_USD_PER_MILLION_TOKENS", "0"))
        cost = (Decimal(input_tokens) * input_rate + Decimal(output_tokens) * output_rate) / Decimal(1_000_000)
        return CopilotGeneration(text, self.model, input_tokens, output_tokens, total_tokens, cost, "USD")

    def select_article_ids(self, query: str, article_ids: list[str], context: str | None) -> list[str]:
        """Use Gemini only as a bounded fallback to choose from known article IDs."""
        if not self.configured or not article_ids:
            return []
        prompt = (
            "Choose up to three GEOlyse help article IDs that best match the user's question. "
            "Return JSON only, exactly like {\"article_ids\":[\"id\"]}. Do not invent IDs.\n"
            f"ALLOWED ARTICLE IDS: {article_ids[:50]}\nCONTEXT: {context or 'global'}\nQUESTION: {query[:4000]}"
        )
        try:
            raw = self._request(prompt, 120)
            candidates = raw.get("candidates") or []
            parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
            response_text = "".join(str(part.get("text", "")) for part in parts).strip()
            data = json.loads(response_text.removeprefix("```json").removesuffix("```").strip())
            selected = data.get("article_ids", [])
            if not isinstance(selected, list):
                return []
            allowed = set(article_ids)
            return [article_id for article_id in selected if isinstance(article_id, str) and article_id in allowed][:3]
        except (CopilotProviderError, ValueError, TypeError, json.JSONDecodeError):
            return []

    def _request(self, prompt: str, max_output_tokens: int) -> dict[str, Any]:
        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        semaphore = self._request_semaphore()
        try:
            with semaphore:
                response = requests.post(
                    endpoint,
                    params={"key": self.api_key},
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {"maxOutputTokens": max_output_tokens},
                    },
                    timeout=self.timeout,
                )
                response.raise_for_status()
                payload = response.json()
        except (requests.RequestException, ValueError) as exc:
            raise CopilotProviderError("Gemini request failed") from exc
        if not isinstance(payload, dict):
            raise CopilotProviderError("Gemini returned an invalid response")
        return payload

    @classmethod
    def _request_semaphore(cls) -> threading.BoundedSemaphore:
        limit = max(1, int(os.getenv("COPILOT_MAX_CONCURRENT_REQUESTS", "2")))
        with cls._semaphore_lock:
            if cls._semaphore is None or cls._semaphore_limit != limit:
                cls._semaphore = threading.BoundedSemaphore(limit)
                cls._semaphore_limit = limit
            return cls._semaphore
