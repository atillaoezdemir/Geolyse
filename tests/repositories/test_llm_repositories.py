from __future__ import annotations

from uuid import uuid4

from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMStepRun import LLMStepRunMode, LLMStepRunStatus
from packages.core.db.repositories.LLMCriterionRepository import LLMCriterionRepository
from packages.core.db.repositories.LLMStepResultRepository import LLMStepResultRepository
from packages.core.db.repositories.LLMStepRunRepository import LLMStepRunRepository
from packages.core.db.repositories.ProjectRepository import ProjectRepository


class TestLLMRepositories:
    def test_step_history_returns_latest_runs_with_result_summary(
        self,
        db_session,
    ) -> None:
        project = ProjectRepository.create(
            session=db_session,
            name="History Project",
            domain="history.example",
            base_url="https://history.example",
        )
        criterion = LLMCriterion(
            id=uuid4(),
            code="authority",
            description="Authority",
            required_input_keys=[],
            expected_output_schema={"score": "number"},
            is_active=True,
        )
        db_session.add(criterion)
        db_session.flush()

        step_run = LLMStepRunRepository.create(
            session=db_session,
            project_id=project.id,
            criterion_id=criterion.id,
            resolved_context={"page_previews": []},
            provider="gemini",
        )
        db_session.flush()

        LLMStepRunRepository.update_status(
            session=db_session,
            step_run=step_run,
            status=LLMStepRunStatus.NOT_CONFIGURED,
        )
        LLMStepResultRepository.create_or_update(
            session=db_session,
            step_run_id=step_run.id,
            payload={"status": "not_configured"},
            score=None,
            summary="Gemini provider is not configured yet.",
            structured_output=None,
        )
        db_session.flush()

        history = LLMStepRunRepository.find_history_by_project(
            session=db_session,
            project_id=project.id,
        )

        assert len(history) == 1
        assert str(history[0].run_id) == str(step_run.id)
        assert history[0].criteria_code == "authority"
        assert history[0].status == LLMStepRunStatus.NOT_CONFIGURED
        assert history[0].result_score is None
        assert history[0].result_summary == "Gemini provider is not configured yet."
        assert history[0].result_structured_output is None

    def test_find_children_by_parent_ids_returns_child_page_runs(
        self,
        db_session,
    ) -> None:
        project = ProjectRepository.create(
            session=db_session,
            name="Child History Project",
            domain="child-history.example",
            base_url="https://child-history.example",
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

        parent_run = LLMStepRunRepository.create(
            session=db_session,
            project_id=project.id,
            criterion_id=criterion.id,
            resolved_context={"page_previews": [{"url": "https://child-history.example/a"}]},
            provider="gemini",
            mode=LLMStepRunMode.PER_PAGE,
        )
        child_run = LLMStepRunRepository.create(
            session=db_session,
            project_id=project.id,
            criterion_id=criterion.id,
            resolved_context={"page_previews": [{"url": "https://child-history.example/a"}]},
            provider="gemini",
            mode=LLMStepRunMode.PER_PAGE,
            parent_step_run_id=parent_run.id,
            page_url="https://child-history.example/a",
        )
        LLMStepRunRepository.update_status(
            session=db_session,
            step_run=child_run,
            status=LLMStepRunStatus.COMPLETED,
        )
        LLMStepResultRepository.create_or_update(
            session=db_session,
            step_run_id=child_run.id,
            payload={"status": "completed"},
            score=0.8,
            summary="Good coverage.",
            structured_output={"score": 0.8},
        )
        db_session.flush()

        children = LLMStepRunRepository.find_children_by_parent_ids(
            session=db_session,
            parent_run_ids=[parent_run.id],
        )

        assert len(children) == 1
        assert str(children[0].parent_step_run_id) == str(parent_run.id)
        assert children[0].page_url == "https://child-history.example/a"
        assert children[0].result_score == 0.8

    def test_criterion_repository_filters_inactive_rows(
        self,
        db_session,
    ) -> None:
        active_criterion = LLMCriterion(
            id=uuid4(),
            code="citability",
            description="Citability",
            required_input_keys=[],
            expected_output_schema={},
            is_active=True,
        )
        inactive_criterion = LLMCriterion(
            id=uuid4(),
            code="legacy",
            description="Legacy",
            required_input_keys=[],
            expected_output_schema={},
            is_active=False,
        )
        db_session.add(active_criterion)
        db_session.add(inactive_criterion)
        db_session.flush()

        active_rows = LLMCriterionRepository.find_active(db_session)

        assert [row.code for row in active_rows] == ["citability"]
