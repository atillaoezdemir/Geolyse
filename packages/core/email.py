from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Protocol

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


class AwsSesEmailService:
    """SES v2 adapter using the ECS task role credential provider."""

    def __init__(self, *, sender: str, region: str, client: Any | None = None) -> None:
        self._sender = sender
        self._client = client or _ses_client(region)

    def send(self, message: EmailMessage) -> None:
        self._client.send_email(
            FromEmailAddress=self._sender,
            Destination={"ToAddresses": [message.recipient]},
            Content={
                "Simple": {
                    "Subject": {"Data": message.subject, "Charset": "UTF-8"},
                    "Body": {"Text": {"Data": message.body, "Charset": "UTF-8"}},
                }
            },
        )


def pipeline_email_notifications_enabled() -> bool:
    return os.getenv("PIPELINE_EMAIL_NOTIFICATIONS_ENABLED", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def get_email_service() -> EmailService:
    if not pipeline_email_notifications_enabled():
        return NoOpEmailService()
    provider = os.getenv("PIPELINE_EMAIL_PROVIDER", "").strip().lower()
    sender = os.getenv("PIPELINE_EMAIL_SENDER", "").strip()
    region = os.getenv("PIPELINE_EMAIL_REGION", "").strip()
    if provider != "ses" or not sender or not region:
        raise RuntimeError("Email notifications require SES provider, sender, and region configuration.")
    return AwsSesEmailService(sender=sender, region=region)


def _ses_client(region: str) -> Any:
    import boto3

    return boto3.client("sesv2", region_name=region)
