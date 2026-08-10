from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Protocol

import requests
from requests import HTTPError


class LLMClient(Protocol):
    @property
    def provider(self) -> str:
        pass

    @property
    def model(self) -> str:
        pass

    def generate(self, prompt: str) -> str:
        pass


@dataclass
class GeminiClient:
    api_key: str | None = None
    model_name: str | None = None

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
        self.model_name = self.model_name or os.getenv("GEMINI_MODEL", "gemini-2.5-flash-lite")
        if not self.api_key:
            raise RuntimeError("GEMINI_API_KEY is not configured")

    def generate(self, prompt: str) -> str:
        endpoint = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent"
        )
        response = requests.post(
            endpoint,
            params={"key": self.api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=60,
        )
        try:
            response.raise_for_status()
        except HTTPError as exc:
            status_code = response.status_code
            reason = response.reason or "HTTP error"
            raise RuntimeError(f"Gemini request failed with {status_code}: {reason}") from exc
        payload = response.json()
        candidates = payload.get("candidates") or []
        if not candidates:
            raise RuntimeError("Gemini returned no candidates")
        parts = candidates[0].get("content", {}).get("parts") or []
        text = "".join(part.get("text", "") for part in parts)
        if not text.strip():
            raise RuntimeError("Gemini returned an empty text response")
        return text.strip()
