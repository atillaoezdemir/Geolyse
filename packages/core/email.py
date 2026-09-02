from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Protocol

from packages.core.logging import get_logger


@dataclass(frozen=True)
class EmailMessage:
    recipient: str
    subject: str
    body: str


class EmailService(Protocol):
    def send(self, message: EmailMessage) -> None:
        """Deliver a provider-independent email message."""


class NoOpEmailService:
    """Safe default until a concrete delivery provider is configured."""

    def send(self, message: EmailMessage) -> None:
        get_logger(__name__).warning(
            "email_delivery_skipped_no_provider",
            extra={"subject": message.subject},
        )


def pipeline_email_notifications_enabled() -> bool:
    return os.getenv("PIPELINE_EMAIL_NOTIFICATIONS_ENABLED", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def get_email_service() -> EmailService:
    """Single wiring seam for a future concrete email provider."""
    return NoOpEmailService()
