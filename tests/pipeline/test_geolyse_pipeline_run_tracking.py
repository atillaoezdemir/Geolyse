from __future__ import annotations

import asyncio
from contextlib import contextmanager
from pathlib import Path
import sys
from uuid import uuid4

import pytest

import packages.core.db.models  # noqa: F401
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.db.models.Project import Project
from packages.core.pipeline_runs import PipelineRunStageStatus, PipelineRunStatus

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "services" / "pipeline" / "src"))

from flows.geolyse_pipeline_flow import PipelineRunTracker, geolyse_pipeline_flow


@contextmanager
def _session_context(session):
    yield session


async def _noop_worker_flow(**kwargs) -> None:
    return None


async def _noop_llm_flow(**kwargs) -> list[dict[str, object]]:
    return []


async def _skipped_llm_flow(**kwargs) -> dict[str, object]:
    return {
        "skipped": True,
        "skip_reason": "GEMINI_API_KEY is not configured",
        "page_count": 0,
        "provider": "gemini",
    }


def _create_project(db_session) -> Project:
    project = Project(
        name="Example",
        domain=f"{uuid4()}.example.com",
        base_url="https://example.com",
        website_url="https://example.com",
        sitemap_url="https://example.com/sitemap.xml",
        keywords=[],
        data_sources=[],
        allowed_hosts=["example.com"],
        include_path_prefixes=["/"],
        exclude_path_prefixes=[],
    )
    db_session.add(project)
    db_session.flush()
    return project


class TestGeolysePipelineRunTracking:
    def test_worker_success_dispatches_completion_notification_after_status_persists(
        self, db_session, mocker
    ) -> None:
        project = _create_project(db_session)
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="project-analysis",
            project_id=project.id,
        )
        db_session.flush()
        mocker.patch(
            "flows.geolyse_pipeline_flow.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        mocker.patch("flows.geolyse_pipeline_flow.get_run_logger", return_value=mocker.Mock())
        notification = mocker.patch(
            "flows.geolyse_pipeline_flow.deliver_pipeline_completion_notification"
        )

        tracker = PipelineRunTracker(pipeline_run.id, "project-analysis", None)
        tracker.mark_running()
        tracker.mark_succeeded()

        assert pipeline_run.status == PipelineRunStatus.SUCCEEDED
        notification.assert_called_once_with(pipeline_run.id)

    def test_worker_start_preserves_cancelling_state(self, db_session, mocker) -> None:
        project = _create_project(db_session)
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="project-analysis",
            project_id=project.id,
        )
        PipelineRunRepository.transition_status(
            db_session, pipeline_run, PipelineRunStatus.CANCELLING
        )
        db_session.flush()
        mocker.patch(
            "flows.geolyse_pipeline_flow.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        tracker = PipelineRunTracker(pipeline_run.id, "project-analysis", str(uuid4()))
        with pytest.raises(asyncio.CancelledError):
            tracker.mark_running()

        assert pipeline_run.status == PipelineRunStatus.CANCELLING

    def test_worker_failure_does_not_overwrite_cancelling_state(
        self, db_session, mocker
    ) -> None:
        project = _create_project(db_session)
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="project-analysis",
            project_id=project.id,
        )
        PipelineRunRepository.transition_status(
            db_session, pipeline_run, PipelineRunStatus.CANCELLING
        )
        db_session.flush()
        mocker.patch(
            "flows.geolyse_pipeline_flow.get_session",
            side_effect=lambda: _session_context(db_session),
        )

        tracker = PipelineRunTracker(pipeline_run.id, "project-analysis", None)
        tracker.mark_failed(RuntimeError("late worker failure"))

        assert pipeline_run.status == PipelineRunStatus.CANCELLING
        assert pipeline_run.error_message is None

    def test_geolyse_pipeline_flow_marks_run_succeeded(
        self,
        db_session,
        mocker,
    ) -> None:
        project = _create_project(db_session)
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="geolyse-pipeline-flow",
            project_id=project.id,
        )
        db_session.flush()

        mocker.patch(
            "flows.geolyse_pipeline_flow.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        mocker.patch("flows.geolyse_pipeline_flow.get_run_logger", return_value=mocker.Mock())
        mocker.patch("flows.geolyse_pipeline_flow._current_prefect_flow_run_id", return_value=None)
        sitemap = mocker.patch(
            "flows.geolyse_pipeline_flow.sitemap_flow",
            return_value={"discovered_url_count": 1},
        )
        mocker.patch("flows.geolyse_pipeline_flow.worker_flow", side_effect=_noop_worker_flow)
        pdf_processing = mocker.patch(
            "flows.geolyse_pipeline_flow.pdf_processing_flow",
            return_value={
                "discovered_pdf_count": 1,
                "parsed_pdf_count": 1,
                "terminal_failed_pdf_count": 2,
                "document_metrics": [
                    {
                        "pdf_document_id": str(uuid4()),
                        "status": "normalized",
                        "llm_ready": True,
                        "retry_count": 0,
                        "prefect_flow_run_id": "prefect-flow-1",
                        "tasks": {
                            "parse": {"prefect_task_run_id": "prefect-task-1"},
                            "normalize": {"prefect_task_run_id": "prefect-task-2"},
                        },
                    }
                ],
            },
        )
        mocker.patch("flows.geolyse_pipeline_flow.page_audit_flow", return_value=[])
        mocker.patch(
            "flows.geolyse_pipeline_flow.page_level_geo_evaluation_flow",
            side_effect=_noop_llm_flow,
        )

        asyncio.run(
            geolyse_pipeline_flow.fn(
                pipeline_run_id=pipeline_run.id,
                project_id=project.id,
                worker_limit=1,
            )
        )

        assert pipeline_run.status == PipelineRunStatus.SUCCEEDED
        assert pipeline_run.started_at is not None
        assert pipeline_run.completed_at is not None
        assert sitemap.call_args.kwargs["max_discovered_urls"] is None
        assert pdf_processing.call_args.kwargs["max_pdf_documents"] is None
        stages = PipelineRunRepository.find_stages(db_session, pipeline_run.id)
        assert [stage.stage_name for stage in stages] == [
            "discovery",
            "html_crawl",
            "pdf_processing",
            "page_audit",
            "llm_evaluation",
            "pdf_llm_evaluation",
            "page_content_aggregation",
            "project_content_aggregation",
            "comparison_report",
        ]
        pdf_stage = next(stage for stage in stages if stage.stage_name == "pdf_processing")
        assert pdf_stage.metrics["document_metrics"][0]["status"] == "normalized"
        assert pdf_stage.metrics["document_metrics"][0]["tasks"]["parse"]["prefect_task_run_id"] == (
            "prefect-task-1"
        )
        assert pdf_stage.error_count == 2
        assert pipeline_run.error_count == 2

    def test_geolyse_pipeline_flow_marks_run_failed_and_reraises(
        self,
        db_session,
        mocker,
    ) -> None:
        project = _create_project(db_session)
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="geolyse-pipeline-flow",
            project_id=project.id,
        )
        db_session.flush()

        mocker.patch(
            "flows.geolyse_pipeline_flow.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        mocker.patch("flows.geolyse_pipeline_flow.get_run_logger", return_value=mocker.Mock())
        mocker.patch("flows.geolyse_pipeline_flow._current_prefect_flow_run_id", return_value=None)
        mocker.patch(
            "flows.geolyse_pipeline_flow.sitemap_flow",
            side_effect=RuntimeError("sitemap failed"),
        )

        with pytest.raises(RuntimeError, match="sitemap failed"):
            asyncio.run(
                geolyse_pipeline_flow.fn(
                    pipeline_run_id=pipeline_run.id,
                    project_id=project.id,
                    discovery_limit=1,
                    worker_limit=1,
                )
            )

        assert pipeline_run.status == PipelineRunStatus.FAILED
        assert pipeline_run.error_type == "RuntimeError"
        assert pipeline_run.error_message == "sitemap failed"
        assert pipeline_run.completed_at is not None

    def test_geolyse_pipeline_flow_skips_unconfigured_llm_and_continues(
        self,
        db_session,
        mocker,
    ) -> None:
        project = _create_project(db_session)
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="project-analysis",
            project_id=project.id,
        )
        db_session.flush()

        mocker.patch(
            "flows.geolyse_pipeline_flow.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        mocker.patch("flows.geolyse_pipeline_flow.get_run_logger", return_value=mocker.Mock())
        mocker.patch("flows.geolyse_pipeline_flow._current_prefect_flow_run_id", return_value=None)
        mocker.patch(
            "flows.geolyse_pipeline_flow.page_level_geo_evaluation_flow",
            side_effect=_skipped_llm_flow,
        )

        asyncio.run(
            geolyse_pipeline_flow.fn(
                pipeline_run_id=pipeline_run.id,
                project_id=project.id,
                llm_only=True,
            )
        )

        assert pipeline_run.status == PipelineRunStatus.SUCCEEDED
        stages = PipelineRunRepository.find_stages(db_session, pipeline_run.id)
        llm_stage = next(stage for stage in stages if stage.stage_name == "llm_evaluation")
        assert llm_stage.status == PipelineRunStageStatus.SKIPPED
        assert llm_stage.failure_reason == "GEMINI_API_KEY is not configured"
        assert llm_stage.metrics["provider"] == "gemini"

    def test_llm_failures_finish_pipeline_with_report_not_ready(
        self,
        db_session,
        mocker,
    ) -> None:
        project = _create_project(db_session)
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="project-analysis",
            project_id=project.id,
        )
        db_session.flush()
        url_id = uuid4()
        page_evaluation_id = uuid4()

        mocker.patch(
            "flows.geolyse_pipeline_flow.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        mocker.patch("flows.geolyse_pipeline_flow.get_run_logger", return_value=mocker.Mock())
        mocker.patch("flows.geolyse_pipeline_flow._current_prefect_flow_run_id", return_value=None)
        mocker.patch(
            "flows.geolyse_pipeline_flow._resolve_analysis_scope",
            return_value=[url_id],
        )
        html_llm = mocker.patch(
            "flows.geolyse_pipeline_flow.page_level_geo_evaluation_flow",
            return_value=[{"status": "failed", "provider": "gemini", "model": "test"}],
        )
        pdf_llm = mocker.patch(
            "flows.geolyse_pipeline_flow.project_pdf_geo_evaluation_flow",
            return_value={
                "selected_pdf_count": 1,
                "completed_pdf_count": 0,
                "partial_pdf_count": 0,
                "failed_pdf_count": 1,
                "waiting_pdf_count": 0,
                "retry_count": 2,
                "document_metrics": [
                    {
                        "pdf_document_id": str(uuid4()),
                        "status": "failed",
                        "retry_count": 2,
                        "prefect_flow_run_id": "prefect-flow-1",
                        "prefect_task_run_id": "prefect-task-1",
                    }
                ],
            },
        )
        page_aggregation = mocker.patch(
            "flows.geolyse_pipeline_flow.page_content_aggregation_flow",
            return_value=[
                {
                    "evaluation_run_id": str(page_evaluation_id),
                    "status": "waiting_for_inputs",
                    "provider": "gemini",
                    "model": "test",
                }
            ],
        )
        mocker.patch(
            "flows.geolyse_pipeline_flow.project_content_aggregation_flow",
            return_value={
                "status": "waiting_for_inputs",
                "report_ready": False,
                "provider": "gemini",
                "model": "test",
            },
        )

        asyncio.run(
            geolyse_pipeline_flow.fn(
                pipeline_run_id=pipeline_run.id,
                project_id=project.id,
                llm_only=True,
                html_llm_page_batch_size=4,
                page_aggregation_batch_size=3,
            )
        )

        assert pipeline_run.status == PipelineRunStatus.SUCCEEDED
        assert pipeline_run.result_summary["report_ready"] is False
        stages = PipelineRunRepository.find_stages(db_session, pipeline_run.id)
        llm_stage = next(stage for stage in stages if stage.stage_name == "llm_evaluation")
        page_stage = next(
            stage for stage in stages if stage.stage_name == "page_content_aggregation"
        )
        pdf_llm_stage = next(stage for stage in stages if stage.stage_name == "pdf_llm_evaluation")
        assert llm_stage.error_count == 1
        assert page_stage.error_count == 1
        assert pdf_llm.call_args.kwargs["pdf_batch_size"] == 5
        assert html_llm.call_args.kwargs["html_llm_page_batch_size"] == 4
        assert page_aggregation.call_args.kwargs["page_aggregation_batch_size"] == 3
        assert pdf_llm_stage.error_count == 1
        assert pdf_llm_stage.metrics["document_metrics"][0]["prefect_task_run_id"] == "prefect-task-1"
