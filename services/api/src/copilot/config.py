from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class CopilotSettings:
    enabled: bool
    retention_days: int
    max_message_chars: int
    max_context_tokens: int
    max_output_tokens: int
    action_ttl_seconds: int
    max_concurrent_requests: int

    @classmethod
    def from_env(cls) -> "CopilotSettings":
        return cls(
            enabled=os.getenv("COPILOT_ENABLED", "false").strip().lower() in {"1", "true", "yes"},
            retention_days=int(os.getenv("COPILOT_RETENTION_DAYS", "30")),
            max_message_chars=int(os.getenv("COPILOT_MAX_MESSAGE_CHARS", "4000")),
            max_context_tokens=int(os.getenv("COPILOT_MAX_CONTEXT_TOKENS", "8000")),
            max_output_tokens=int(os.getenv("COPILOT_MAX_OUTPUT_TOKENS", "800")),
            action_ttl_seconds=int(os.getenv("COPILOT_ACTION_TTL_SECONDS", "600")),
            max_concurrent_requests=int(os.getenv("COPILOT_MAX_CONCURRENT_REQUESTS", "2")),
        )
