from datetime import datetime, timezone
from typing import Any

from fastapi.testclient import TestClient

from packages.core.db.models.LLMStepRun import LLMStepRunMode, LLMStepRunStatus
from services.api.src.llm.schemas import (
    CustomerInputsResponseDto,
    DerivedVariablesResponseDto,
    LLMContextPageDto,
    LLMPagePreviewExcludedDto,
    LLMPagePreviewDto,
    LLMPagePreviewListResponseDto,
    LLMStepBatchExecutionResponseDto,
    LLMStepExecutionResponseDto,
    LLMStepHistoryItemDto,
    LLMStepPageResultDto,
)

LLM_TEST_STARTED_AT = datetime(2026, 6, 23, 10, 0, tzinfo=timezone.utc)
LLM_TEST_FINISHED_AT = datetime(2026, 6, 23, 10, 0, 1, tzinfo=timezone.utc)


class TestLLMRouter:
    def test_upsert_customer_inputs_success(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mock_response = CustomerInputsResponseDto(
            project_id="12345678-1234-5678-1234-567812345678",
            inputs={"target_location": "Wuerzburg"},
        )
        mock_service = mocker.patch(
            "services.api.src.llm.router.save_customer_inputs",
            return_value=mock_response,
        )

        response = client.post(
            "/projects/12345678-1234-5678-1234-567812345678/llm/customer-inputs",
            json={"inputs": {"target_location": "Wuerzburg"}},
        )

        assert response.status_code == 200
        assert response.json() == {
            "project_id": "12345678-1234-5678-1234-567812345678",
            "inputs": {"target_location": "Wuerzburg"},
        }
        mock_service.assert_called_once_with(
            project_id="12345678-1234-5678-1234-567812345678",
            inputs={"target_location": "Wuerzburg"},
        )

    def test_get_derived_variables_success(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mock_response = DerivedVariablesResponseDto(
            project_id="12345678-1234-5678-1234-567812345678",
            variables={"audience_summary": "Families"},
        )
        mock_service = mocker.patch(
            "services.api.src.llm.router.get_derived_variables",
            return_value=mock_response,
        )

        response = client.get("/projects/12345678-1234-5678-1234-567812345678/llm/derived-variables")

        assert response.status_code == 200
        assert response.json() == {
            "project_id": "12345678-1234-5678-1234-567812345678",
            "variables": {"audience_summary": "Families"},
        }
        mock_service.assert_called_once_with(project_id="12345678-1234-5678-1234-567812345678")

    def test_get_page_previews_success(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mock_response = LLMPagePreviewListResponseDto(
            project_id="12345678-1234-5678-1234-567812345678",
            included_urls=[
                LLMPagePreviewDto(
                    url="https://example.com/page-1",
                    h1="Headline",
                    content_preview="Preview one",
                )
            ],
            excluded_urls=[
                LLMPagePreviewExcludedDto(
                    url="https://example.com/page-2",
                    reason="not_fetched",
                )
            ],
        )
        mock_service = mocker.patch(
            "services.api.src.llm.router.get_page_previews",
            return_value=mock_response,
        )

        response = client.get("/projects/12345678-1234-5678-1234-567812345678/llm-page-previews")

        assert response.status_code == 200
        data: dict[str, Any] = response.json()
        assert data["included_urls"] == [
            {
                "url": "https://example.com/page-1",
                "h1": "Headline",
                "content_preview": "Preview one",
            }
        ]
        assert data["excluded_urls"] == [
            {
                "url": "https://example.com/page-2",
                "reason": "not_fetched",
            }
        ]
        mock_service.assert_called_once_with(project_id="12345678-1234-5678-1234-567812345678")

    def test_start_step_success(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mock_response = LLMStepExecutionResponseDto(
            run_id="22345678-1234-5678-1234-567812345678",
            project_id="12345678-1234-5678-1234-567812345678",
            criteria_code="coverage",
            status=LLMStepRunStatus.NOT_CONFIGURED,
            provider="gemini",
            missing_input_keys=["target_customer"],
            context_pages=[
                LLMContextPageDto(
                    url="https://example.com/page-1",
                    title="Headline",
                )
            ],
            result_score=None,
            result_summary="Gemini provider is not configured yet.",
            result_structured_output=None,
            result_payload={"status": "not_configured"},
            started_at=LLM_TEST_STARTED_AT,
            finished_at=LLM_TEST_FINISHED_AT,
        )
        mock_service = mocker.patch(
            "services.api.src.llm.router.execute_step",
            return_value=mock_response,
        )

        response = client.post("/projects/12345678-1234-5678-1234-567812345678/llm/steps/coverage")

        assert response.status_code == 200
        assert response.json()["status"] == "not_configured"
        assert response.json()["context_pages"] == [
            {
                "url": "https://example.com/page-1",
                "title": "Headline",
            }
        ]
        mock_service.assert_called_once_with(
            project_id="12345678-1234-5678-1234-567812345678",
            criteria_code="coverage",
            mode=LLMStepRunMode.AGGREGATE,
            request=None,
        )

    def test_get_step_history_success(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mock_response = [
            LLMStepHistoryItemDto(
                run_id="22345678-1234-5678-1234-567812345678",
                criteria_code="authority",
                criteria_description="Authority",
                mode=LLMStepRunMode.AGGREGATE,
                status=LLMStepRunStatus.NOT_CONFIGURED,
                provider="gemini",
                error_message=None,
                context_pages=[
                    LLMContextPageDto(
                        url="https://example.com/page-1",
                        title="Headline",
                    )
                ],
                result_score=None,
                result_summary="Gemini provider is not configured yet.",
                result_structured_output=None,
                result_payload={"status": "not_configured"},
                started_at=LLM_TEST_STARTED_AT,
                finished_at=LLM_TEST_FINISHED_AT,
            )
        ]
        mock_service = mocker.patch(
            "services.api.src.llm.router.get_step_history",
            return_value=mock_response,
        )

        response = client.get("/projects/12345678-1234-5678-1234-567812345678/llm/steps/history")

        assert response.status_code == 200
        assert response.json()[0]["criteria_code"] == "authority"
        assert response.json()[0]["context_pages"] == [
            {
                "url": "https://example.com/page-1",
                "title": "Headline",
            }
        ]
        mock_service.assert_called_once_with(project_id="12345678-1234-5678-1234-567812345678")

    def test_start_step_per_page_success(
        self,
        client: TestClient,
        mocker,
    ) -> None:
        mock_response = LLMStepBatchExecutionResponseDto(
            batch_run_id="32345678-1234-5678-1234-567812345678",
            project_id="12345678-1234-5678-1234-567812345678",
            criteria_code="coverage",
            mode=LLMStepRunMode.PER_PAGE,
            provider="gemini",
            total_pages=1,
            completed_pages=1,
            failed_pages=0,
            not_configured_pages=0,
            context_pages=[
                LLMContextPageDto(
                    url="https://example.com/page-1",
                    title="Headline",
                )
            ],
            page_results=[
                LLMStepPageResultDto(
                    run_id="42345678-1234-5678-1234-567812345678",
                    url="https://example.com/page-1",
                    title="Headline",
                    status=LLMStepRunStatus.COMPLETED,
                    provider="gemini",
                    missing_input_keys=[],
                    context_pages=[
                        LLMContextPageDto(
                            url="https://example.com/page-1",
                            title="Headline",
                        )
                    ],
                    result_score=0.8,
                    result_summary="Good coverage.",
                    result_structured_output={"score": 0.8},
                    result_payload={"status": "completed"},
                    started_at=LLM_TEST_STARTED_AT,
                    finished_at=LLM_TEST_FINISHED_AT,
                )
            ],
            started_at=LLM_TEST_STARTED_AT,
            finished_at=LLM_TEST_FINISHED_AT,
        )
        mock_service = mocker.patch(
            "services.api.src.llm.router.execute_step",
            return_value=mock_response,
        )

        response = client.post(
            "/projects/12345678-1234-5678-1234-567812345678/llm/steps/coverage?mode=per_page",
            json={"urls": ["https://example.com/page-1"]},
        )

        assert response.status_code == 200
        assert response.json()["mode"] == "per_page"
        assert response.json()["page_results"][0]["url"] == "https://example.com/page-1"
        mock_service.assert_called_once()
