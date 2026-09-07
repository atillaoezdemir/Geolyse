import logging

import pytest

from packages.core.email import AwsSesEmailService, EmailMessage


class FakeSesClient:
    def __init__(self) -> None:
        self.requests: list[dict] = []

    def send_email(self, **kwargs) -> None:
        self.requests.append(kwargs)


def test_ses_email_service_uses_configured_sender_and_simple_message() -> None:
    client = FakeSesClient()
    service = AwsSesEmailService(sender="sender@example.com", region="eu-central-1", client=client)

    service.send(EmailMessage("recipient@example.com", "Completed", "Pipeline completed"))

    assert client.requests == [{
        "FromEmailAddress": "sender@example.com",
        "Destination": {"ToAddresses": ["recipient@example.com"]},
        "Content": {"Simple": {
            "Subject": {"Data": "Completed", "Charset": "UTF-8"},
            "Body": {"Text": {"Data": "Pipeline completed", "Charset": "UTF-8"}},
        }},
    }]


def test_ses_email_service_sends_html_body_when_available() -> None:
    client = FakeSesClient()
    service = AwsSesEmailService(sender="sender@example.com", region="eu-central-1", client=client)

    service.send(
        EmailMessage(
            "recipient@example.com",
            "Completed",
            "Pipeline completed",
            html_body="<p>Pipeline completed</p>",
        )
    )

    body = client.requests[0]["Content"]["Simple"]["Body"]
    assert body["Text"] == {"Data": "Pipeline completed", "Charset": "UTF-8"}
    assert body["Html"] == {"Data": "<p>Pipeline completed</p>", "Charset": "UTF-8"}


class RejectingSesClient:
    def send_email(self, **kwargs) -> None:
        raise FakeAwsClientError("MessageRejected")


class FakeAwsClientError(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.response = {"Error": {"Code": code}}


def test_ses_email_service_logs_diagnostics_when_provider_rejects_message(caplog) -> None:
    service = AwsSesEmailService(
        sender="sender@example.com",
        region="eu-central-1",
        client=RejectingSesClient(),
    )

    with caplog.at_level(logging.ERROR), pytest.raises(FakeAwsClientError):
        service.send(EmailMessage("recipient@example.com", "Completed", "Pipeline completed"))

    record = next(record for record in caplog.records if record.message == "ses_send_email_failed")
    assert record.aws_error_code == "MessageRejected"
    assert record.aws_region == "eu-central-1"
    assert record.email_operation == "SendEmail"
    assert record.email_sender == "sender@example.com"
    assert record.email_recipients == ["recipient@example.com"]
