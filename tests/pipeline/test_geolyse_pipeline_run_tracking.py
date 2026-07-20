from __future__ import annotations

import asyncio
from contextlib import contextmanager
from pathlib import Path
import sys
from uuid import uuid4

import pytest

import packages.core.db.models  # noqa: F401
from packages.core.db.repositories.PipelineRunRepository import PipelineRunRepository
from packages.core.pipeline_runs import PipelineRunStatus

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "services" / "pipeline" / "src"))

from flows.geolyse_pipeline_flow import geolyse_pipeline_flow


@contextmanager
def _session_context(session):
    yield session


async def _noop_worker_flow(**kwargs) -> None:
    return None


class TestGeolysePipelineRunTracking:
    def test_geolyse_pipeline_flow_marks_run_succeeded(
        self,
        db_session,
        mocker,
    ) -> None:
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="geolyse-pipeline-flow",
        )
        db_session.flush()

        mocker.patch(
            "flows.geolyse_pipeline_flow.get_session",
            side_effect=lambda: _session_context(db_session),
        )
        mocker.patch("flows.geolyse_pipeline_flow.get_run_logger", return_value=mocker.Mock())
        mocker.patch("flows.geolyse_pipeline_flow._current_prefect_flow_run_id", return_value=None)
        mocker.patch("flows.geolyse_pipeline_flow.sitemap_flow")
        mocker.patch("flows.geolyse_pipeline_flow.worker_flow", side_effect=_noop_worker_flow)
        mocker.patch("flows.geolyse_pipeline_flow.domain_sample_classification_flow")

        asyncio.run(
            geolyse_pipeline_flow.fn(
                pipeline_run_id=pipeline_run.id,
                project_id=uuid4(),
                discovery_limit=1,
                worker_limit=1,
                classification_limit=1,
            )
        )

        assert pipeline_run.status == PipelineRunStatus.SUCCEEDED
        assert pipeline_run.started_at is not None
        assert pipeline_run.completed_at is not None

    def test_geolyse_pipeline_flow_marks_run_failed_and_reraises(
        self,
        db_session,
        mocker,
    ) -> None:
        pipeline_run = PipelineRunRepository.create_queued(
            session=db_session,
            pipeline_name="geolyse-pipeline-flow",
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
                    project_id=uuid4(),
                    discovery_limit=1,
                    worker_limit=1,
                    classification_limit=1,
                )
            )

        assert pipeline_run.status == PipelineRunStatus.FAILED
        assert pipeline_run.error_type == "RuntimeError"
        assert pipeline_run.error_message == "sitemap failed"
        assert pipeline_run.completed_at is not None
