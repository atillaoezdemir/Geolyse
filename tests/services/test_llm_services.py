from __future__ import annotations

from contextlib import contextmanager
from uuid import UUID
from uuid import uuid4

from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMStepRun import LLMStepRunMode, LLMStepRunStatus
from packages.core.db.models.Page import Page
from packages.core.db.models.PageSnapshot import PageSnapshot
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from packages.core.db.repositories.LLMCustomerInputRepository import LLMCustomerInputRepository
from packages.core.db.repositories.LLMStepResultRepository import LLMStepResultRepository
from packages.core.db.repositories.LLMStepRunRepository import LLMStepRunRepository
from packages.core.db.repositories.ProjectRepository import ProjectRepository
from packages.core.db.repositories.URLRepository import URLRepository
from services.api.src.llm.context_resolver import LLMContextResolver
from services.api.src.llm.provider import GeminiAPIProvider, GeminiPlaceholderProvider
from services.api.src.llm.schemas import (
    LLMStepBatchExecutionResponseDto,
    LLMStepExecutionResponseDto,
)
from services.api.src.llm.services import (
    execute_step,
    get_page_previews,
    get_step_history,
    save_customer_inputs,
)


@contextmanager
def _session_context(db_session):
    yield db_session


def _store_page_snapshot(db_session, url_obj, h1: str, text_content: str) -> None:
    db_session.add(
        URLContentSnapshot(
            id=uuid4(),
            url_id=url_obj.id,
            raw_html=f"<h1>{h1}</h1><p>{text_content}</p>",
            text_content=text_content,
            h1=h1,
            title=h1,
            source_hash=str(uuid4()).replace("-", ""),
            final_url=url_obj.url,
            status_code=200,
            content_type="text/html",
            content_length=len(text_content),
            extractor_version="test",
            is_complete=True,
        )
    )


class TestLLMServices:
    def test_context_resolver_uses_only_urls_and_excludes_unfetched_or_empty_pages(
        self,
        db_session,
    ) -> None:
        project = ProjectRepository.create(
            session=db_session,
            name="Resolver Project",
            domain="resolver.example",
            base_url="https://resolver.example",
        )
        criterion = LLMCriterion(
            id=uuid4(),
            code="coverage",
            description="Coverage",
            required_input_keys=["target_location", "special_context"],
            expected_output_schema={"score": "number"},
            is_active=True,
        )
        db_session.add(criterion)
        db_session.flush()

        LLMCustomerInputRepository.upsert_many(
            session=db_session,
            project_id=project.id,
            values={"target_location": "Wuerzburg"},
        )
        URLRepository.upsert(
            session=db_session,
            project_id=project.id,
            url="https://resolver.example/complete",
        )
        complete_url = URLRepository.find_by_project_and_url(
            session=db_session,
            project_id=project.id,
            url="https://resolver.example/complete",
        )
        assert complete_url is not None
        URLRepository.mark_done(db_session, complete_url)
        _store_page_snapshot(db_session, complete_url, "Complete Page", "Useful preview content")

        URLRepository.upsert(
            session=db_session,
            project_id=project.id,
            url="https://resolver.example/pending",
        )

        URLRepository.upsert(
            session=db_session,
            project_id=project.id,
            url="https://resolver.example/empty",
        )
        empty_url = URLRepository.find_by_project_and_url(
            session=db_session,
            project_id=project.id,
            url="https://resolver.example/empty",
        )
        assert empty_url is not None
        URLRepository.mark_done(db_session, empty_url)

        legacy_page = Page(
            id=uuid4(),
            run_id=uuid4(),
            url="https://resolver.example/legacy",
            status_code=200,
            content_type="text/html",
        )
        db_session.add(legacy_page)
        db_session.flush()
        db_session.add(
            PageSnapshot(
                id=uuid4(),
                page_id=legacy_page.id,
                h1="Legacy H1",
                text_content="Legacy body",
                first_500_words="Legacy preview",
            )
        )
        db_session.flush()

        context = LLMContextResolver().resolve(
            session=db_session,
            project_id=project.id,
            criterion=criterion,
        )

        assert context.customer_inputs == {"target_location": "Wuerzburg"}
        assert context.derived_variables == {}
        assert context.missing_input_keys == ["special_context"]
        assert context.page_previews == [
            {
                "url": "https://resolver.example/complete/",
                "h1": "Complete Page",
                "content_preview": "Useful preview content",
            }
        ]
        assert context.excluded_urls == [
            {"url": "https://resolver.example/pending/", "reason": "not_fetched"},
            {"url": "https://resolver.example/empty/", "reason": "missing_content"},
        ]

    def test_save_customer_inputs_upserts_values(
        self,
        db_session,
        mocker,
    ) -> None:
        project = ProjectRepository.create(
            session=db_session,
            name="Input Project",
            domain="inputs.example",
            base_url="https://inputs.example",
        )
        db_session.flush()

        mocker.patch(
            "services.api.src.llm.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        first_response = save_customer_inputs(
            project_id=str(project.id),
            inputs={"target_customer": "Students"},
        )
        second_response = save_customer_inputs(
            project_id=str(project.id),
            inputs={"target_customer": "Families", "special_context": "Summer school"},
        )

        assert first_response is not None
        assert second_response is not None
        assert second_response.inputs == {
            "special_context": "Summer school",
            "target_customer": "Families",
        }

    def test_get_page_previews_returns_included_and_excluded_urls(
        self,
        db_session,
        mocker,
    ) -> None:
        project = ProjectRepository.create(
            session=db_session,
            name="Preview Project",
            domain="preview.example",
            base_url="https://preview.example",
        )
        criterion = LLMCriterion(
            id=uuid4(),
            code="coverage",
            description="Coverage",
            required_input_keys=[],
            expected_output_schema={},
            is_active=True,
        )
        db_session.add(criterion)
        db_session.flush()

        URLRepository.upsert(
            session=db_session,
            project_id=project.id,
            url="https://preview.example/included",
        )
        included_url = URLRepository.find_by_project_and_url(
            session=db_session,
            project_id=project.id,
            url="https://preview.example/included",
        )
        assert included_url is not None
        URLRepository.mark_done(db_session, included_url)
        _store_page_snapshot(db_session, included_url, "Included", "Preview")

        URLRepository.upsert(
            session=db_session,
            project_id=project.id,
            url="https://preview.example/excluded",
        )
        db_session.flush()

        mocker.patch(
            "services.api.src.llm.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        response = get_page_previews(project_id=str(project.id))

        assert response is not None
        assert [preview.dict() for preview in response.included_urls] == [
            {
                "url": "https://preview.example/included/",
                "h1": "Included",
                "content_preview": "Preview",
            }
        ]
        assert [preview.dict() for preview in response.excluded_urls] == [
            {
                "url": "https://preview.example/excluded/",
                "reason": "not_fetched",
            }
        ]

    def test_execute_step_persists_not_configured_run_and_result(
        self,
        db_session,
        mocker,
    ) -> None:
        project = ProjectRepository.create(
            session=db_session,
            name="Step Project",
            domain="step.example",
            base_url="https://step.example",
        )
        criterion = LLMCriterion(
            id=uuid4(),
            code="authority",
            description="Authority",
            required_input_keys=["target_customer"],
            expected_output_schema={"score": "number"},
            is_active=True,
        )
        db_session.add(criterion)
        db_session.flush()

        mocker.patch(
            "services.api.src.llm.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        response = execute_step(
            project_id=str(project.id),
            criteria_code="authority",
            provider=GeminiPlaceholderProvider(),
        )

        assert response is not None
        assert isinstance(response, LLMStepExecutionResponseDto)
        assert response.status == LLMStepRunStatus.NOT_CONFIGURED
        assert response.context_pages == []
        assert response.result_score is None
        assert response.result_summary == "Gemini provider is not configured yet."
        assert response.result_structured_output is None
        assert response.result_payload == {
            "status": "not_configured",
            "criteria_code": "authority",
            "missing_input_keys": ["target_customer"],
            "reason": "Gemini provider is not configured in this slice.",
        }

        step_runs = LLMStepRunRepository.find_history_by_project(
            session=db_session,
            project_id=project.id,
        )
        stored_result = LLMStepResultRepository.find_by_step_run_id(
            session=db_session,
            step_run_id=UUID(response.run_id),
        )

        assert len(step_runs) == 1
        assert step_runs[0].status == LLMStepRunStatus.NOT_CONFIGURED
        assert step_runs[0].result_score is None
        assert step_runs[0].result_structured_output is None
        assert stored_result is not None
        assert stored_result.summary == "Gemini provider is not configured yet."
        assert stored_result.score is None
        assert stored_result.structured_output is None

    def test_execute_step_calls_gemini_when_api_key_is_configured(
        self,
        db_session,
        mocker,
    ) -> None:
        project = ProjectRepository.create(
            session=db_session,
            name="Gemini Project",
            domain="gemini.example",
            base_url="https://gemini.example",
        )
        criterion = LLMCriterion(
            id=uuid4(),
            code="coverage",
            description="Coverage",
            required_input_keys=["target_customer"],
            expected_output_schema={
                "score": "number",
                "summary": "string",
                "gaps": ["string"],
            },
            is_active=True,
        )
        db_session.add(criterion)
        db_session.flush()

        LLMCustomerInputRepository.upsert_many(
            session=db_session,
            project_id=project.id,
            values={"target_customer": "Families"},
        )
        URLRepository.upsert(
            session=db_session,
            project_id=project.id,
            url="https://gemini.example/about",
        )
        included_url = URLRepository.find_by_project_and_url(
            session=db_session,
            project_id=project.id,
            url="https://gemini.example/about",
        )
        assert included_url is not None
        URLRepository.mark_done(db_session, included_url)
        _store_page_snapshot(db_session, included_url, "About", "Helpful content")
        db_session.flush()

        mocker.patch(
            "services.api.src.llm.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        mock_post = mocker.patch("services.api.src.llm.provider.requests.post")
        mock_post.return_value.status_code = 200
        mock_post.return_value.json.return_value = {
            "id": "interaction-1",
            "model": "gemini-3.5-flash",
            "steps": [
                {"type": "thought"},
                {
                    "type": "model_output",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                '{"score": 0.81, "summary": "Coverage is strong for families.", '
                                '"gaps": ["Pricing details are missing."]}'
                            ),
                        }
                    ],
                },
            ],
        }
        mock_post.return_value.raise_for_status.return_value = None

        provider = GeminiAPIProvider()
        provider.config = provider.config.__class__(
            api_key="test-key",
            model="gemini-3.5-flash",
            endpoint="https://generativelanguage.googleapis.com/v1beta/interactions",
            timeout_seconds=30,
            retry_count=1,
        )

        response = execute_step(
            project_id=str(project.id),
            criteria_code="coverage",
            provider=provider,
        )

        assert response is not None
        assert isinstance(response, LLMStepExecutionResponseDto)
        assert response.status == LLMStepRunStatus.COMPLETED
        assert [page.dict() for page in response.context_pages] == [
            {
                "url": "https://gemini.example/about/",
                "title": "About",
            }
        ]
        assert response.result_score == 0.81
        assert response.result_summary == "Coverage is strong for families."
        assert response.result_structured_output == {
            "score": 0.81,
            "summary": "Coverage is strong for families.",
            "gaps": ["Pricing details are missing."],
        }
        assert response.result_payload == {
            "status": "completed",
            "criteria_code": "coverage",
            "provider": "gemini",
            "model": "gemini-3.5-flash",
            "output": {
                "raw_response": {
                    "id": "interaction-1",
                    "model": "gemini-3.5-flash",
                    "steps": [
                        {"type": "thought"},
                        {
                            "type": "model_output",
                            "content": [
                                {
                                    "type": "text",
                                    "text": (
                                        '{"score": 0.81, "summary": "Coverage is strong for families.", '
                                        '"gaps": ["Pricing details are missing."]}'
                                    ),
                                }
                            ],
                        },
                    ],
                },
                "structured_output": {
                    "score": 0.81,
                    "summary": "Coverage is strong for families.",
                    "gaps": ["Pricing details are missing."],
                },
            },
        }
        assert mock_post.call_count == 1

        stored_result = LLMStepResultRepository.find_by_step_run_id(
            session=db_session,
            step_run_id=UUID(response.run_id),
        )
        assert stored_result is not None
        assert stored_result.score == 0.81
        assert stored_result.summary == "Coverage is strong for families."
        assert stored_result.structured_output == {
            "score": 0.81,
            "summary": "Coverage is strong for families.",
            "gaps": ["Pricing details are missing."],
        }

    def test_execute_step_per_page_creates_parent_and_child_runs(
        self,
        db_session,
        mocker,
    ) -> None:
        project = ProjectRepository.create(
            session=db_session,
            name="Per Page Project",
            domain="per-page.example",
            base_url="https://per-page.example",
        )
        criterion = LLMCriterion(
            id=uuid4(),
            code="coverage",
            description="Coverage",
            required_input_keys=["target_customer"],
            expected_output_schema={"score": "number"},
            is_active=True,
        )
        db_session.add(criterion)
        db_session.flush()

        LLMCustomerInputRepository.upsert_many(
            session=db_session,
            project_id=project.id,
            values={"target_customer": "Families"},
        )
        for path, title in [
            ("https://per-page.example/about", "About"),
            ("https://per-page.example/apply", "Apply"),
        ]:
            URLRepository.upsert(
                session=db_session,
                project_id=project.id,
                url=path,
            )
            url_obj = URLRepository.find_by_project_and_url(
                session=db_session,
                project_id=project.id,
                url=path,
            )
            assert url_obj is not None
            URLRepository.mark_done(db_session, url_obj)
            _store_page_snapshot(db_session, url_obj, title, f"{title} content")
        db_session.flush()

        mocker.patch(
            "services.api.src.llm.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        mock_post = mocker.patch("services.api.src.llm.provider.requests.post")
        mock_post.return_value.status_code = 200
        mock_post.return_value.raise_for_status.return_value = None
        mock_post.return_value.json.side_effect = [
            {
                "id": "interaction-1",
                "model": "gemini-2.5-flash-lite",
                "steps": [
                    {
                        "type": "model_output",
                        "content": [{"type": "text", "text": '{"score": 0.7, "summary": "About ok", "gaps": []}'}],
                    }
                ],
            },
            {
                "id": "interaction-2",
                "model": "gemini-2.5-flash-lite",
                "steps": [
                    {
                        "type": "model_output",
                        "content": [{"type": "text", "text": '{"score": 0.9, "summary": "Apply great", "gaps": []}'}],
                    }
                ],
            },
        ]

        provider = GeminiAPIProvider()
        provider.config = provider.config.__class__(
            api_key="test-key",
            model="gemini-2.5-flash-lite",
            endpoint="https://generativelanguage.googleapis.com/v1beta/interactions",
            timeout_seconds=30,
            retry_count=1,
        )

        response = execute_step(
            project_id=str(project.id),
            criteria_code="coverage",
            mode=LLMStepRunMode.PER_PAGE,
            provider=provider,
        )

        assert response is not None
        assert isinstance(response, LLMStepBatchExecutionResponseDto)
        assert response.mode == LLMStepRunMode.PER_PAGE
        assert response.total_pages == 2
        assert response.completed_pages == 2
        assert len(response.page_results) == 2
        assert response.page_results[0].url == "https://per-page.example/about/"
        assert response.page_results[0].result_summary == "About ok"
        assert response.page_results[1].url == "https://per-page.example/apply/"
        assert response.page_results[1].result_summary == "Apply great"

        history = get_step_history(project_id=str(project.id))
        assert history is not None
        assert len(history) == 1
        assert history[0].mode == LLMStepRunMode.PER_PAGE
        assert len(history[0].page_results) == 2

    def test_execute_step_per_page_rejects_invalid_requested_urls(
        self,
        db_session,
        mocker,
    ) -> None:
        project = ProjectRepository.create(
            session=db_session,
            name="Per Page Filter Project",
            domain="per-page-filter.example",
            base_url="https://per-page-filter.example",
        )
        criterion = LLMCriterion(
            id=uuid4(),
            code="coverage",
            description="Coverage",
            required_input_keys=[],
            expected_output_schema={"score": "number"},
            is_active=True,
        )
        db_session.add(criterion)
        db_session.flush()

        URLRepository.upsert(
            session=db_session,
            project_id=project.id,
            url="https://per-page-filter.example/about",
        )
        url_obj = URLRepository.find_by_project_and_url(
            session=db_session,
            project_id=project.id,
            url="https://per-page-filter.example/about",
        )
        assert url_obj is not None
        URLRepository.mark_done(db_session, url_obj)
        _store_page_snapshot(db_session, url_obj, "About", "About content")
        db_session.flush()

        mocker.patch(
            "services.api.src.llm.services.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        try:
            execute_step(
                project_id=str(project.id),
                criteria_code="coverage",
                mode=LLMStepRunMode.PER_PAGE,
                request=type("Request", (), {"urls": ["https://per-page-filter.example/missing"]})(),
                provider=GeminiPlaceholderProvider(),
            )
        except ValueError as exc:
            assert "Invalid or ineligible URLs" in str(exc)
        else:
            raise AssertionError("Expected ValueError for invalid per-page URL filter")
