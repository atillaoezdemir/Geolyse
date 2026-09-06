from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi.testclient import TestClient

from services.api.src.copilot.schemas import CopilotConversationDto, CopilotMessageDto, CopilotPageContextDto


ADMIN_ID = UUID("00000000-0000-0000-0000-000000000001")
CONVERSATION_ID = UUID("10000000-0000-0000-0000-000000000001")
MESSAGE_ID = UUID("20000000-0000-0000-0000-000000000001")
NOW = datetime(2026, 9, 5, tzinfo=timezone.utc)


def _conversation() -> CopilotConversationDto:
    return CopilotConversationDto(
        id=CONVERSATION_ID, project_id=None, locale="en", summary=None, last_message_at=None,
        expires_at=NOW + timedelta(days=30), created_at=NOW,
    )


def test_create_conversation(client: TestClient, mocker) -> None:
    service = mocker.patch("services.api.src.copilot.router.create_conversation", return_value=_conversation())

    response = client.post("/copilot/conversations", json={"locale": "en"})

    assert response.status_code == 201
    assert response.json()["id"] == str(CONVERSATION_ID)
    service.assert_called_once_with(ADMIN_ID, None, "en")


def test_post_message_returns_normal_json_with_page_context(client: TestClient, mocker) -> None:
    response_dto = CopilotMessageDto(
        id=MESSAGE_ID, role="assistant", content="Create projects from the Projects area.",
        sources=[], actions=[], suggested_prompts=[], created_at=NOW,
    )
    service = mocker.patch("services.api.src.copilot.router.post_message", return_value=response_dto)

    page_context = CopilotPageContextDto(
        screen_type="dashboard",
        screen_title="Dashboard",
        screen_param=None,
        project_name=None,
    )
    response = client.post(
        f"/copilot/conversations/{CONVERSATION_ID}/messages",
        json={"content": "How do I create a project?", "page_context": page_context.dict()},
    )

    assert response.status_code == 200
    assert response.json()["content"] == response_dto.content
    service.assert_called_once_with(
        ADMIN_ID,
        CONVERSATION_ID,
        "How do I create a project?",
        page_context=page_context,
    )


def test_confirm_pending_action_with_json_body(client: TestClient, mocker) -> None:
    action_id = UUID("30000000-0000-0000-0000-000000000001")
    result_dto = {"action_id": str(action_id), "status": "succeeded", "result": {"pipeline_run_id": "123"}}
    service = mocker.patch("services.api.src.copilot.router.confirm_action", return_value=result_dto)

    response = client.post(
        f"/copilot/pending-actions/{action_id}/confirm",
        json={"confirmation_token": "secret-token-123"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "succeeded"
    service.assert_called_once_with(ADMIN_ID, action_id, "secret-token-123")


def test_confirm_pending_action_with_query_param_fallback(client: TestClient, mocker) -> None:
    action_id = UUID("30000000-0000-0000-0000-000000000001")
    result_dto = {"action_id": str(action_id), "status": "succeeded", "result": {}}
    service = mocker.patch("services.api.src.copilot.router.confirm_action", return_value=result_dto)

    response = client.post(
        f"/copilot/pending-actions/{action_id}/confirm?confirmation_token=legacy-query-token",
    )

    assert response.status_code == 200
    assert response.json()["status"] == "succeeded"
    service.assert_called_once_with(ADMIN_ID, action_id, "legacy-query-token")


def test_confirm_pending_action_missing_token(client: TestClient) -> None:
    action_id = UUID("30000000-0000-0000-0000-000000000001")
    response = client.post(f"/copilot/pending-actions/{action_id}/confirm")
    assert response.status_code == 422


def test_patch_conversation_summary(client: TestClient, mocker) -> None:
    updated = CopilotConversationDto(
        id=CONVERSATION_ID, project_id=None, locale="en", summary="Custom Project Topic",
        last_message_at=None, expires_at=NOW + timedelta(days=30), created_at=NOW,
    )
    service = mocker.patch("services.api.src.copilot.router.update_conversation_summary", return_value=updated)

    response = client.patch(f"/copilot/conversations/{CONVERSATION_ID}", json={"summary": "Custom Project Topic"})

    assert response.status_code == 200
    assert response.json()["summary"] == "Custom Project Topic"
    service.assert_called_once_with(ADMIN_ID, CONVERSATION_ID, "Custom Project Topic")
