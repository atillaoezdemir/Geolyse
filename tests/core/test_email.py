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
