from __future__ import annotations

from collections.abc import Mapping
from typing import cast
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as postgres_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.orm import Session

from packages.core.db.models.PipelineRunContentEvaluation import PipelineRunContentEvaluation
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun


class ProjectContentEvaluationRepository:
    """PostgreSQL-safe cache operations for project content evaluations."""

    @staticmethod
    def find_by_project_and_input_hash(
        session: Session, project_id: UUID, input_hash: str
    ) -> ProjectContentEvaluationRun | None:
        return session.scalar(
            select(ProjectContentEvaluationRun)
            .where(ProjectContentEvaluationRun.project_id == project_id)
            .where(ProjectContentEvaluationRun.input_hash == input_hash)
            .limit(1)
        )

    @staticmethod
    def claim(
        session: Session, values: Mapping[str, object]
    ) -> tuple[ProjectContentEvaluationRun, bool]:
        """Insert the cache entry once, without poisoning the transaction on conflict."""
        dialect = session.get_bind().dialect.name
        insert = postgres_insert if dialect == "postgresql" else sqlite_insert
        statement = (
            insert(ProjectContentEvaluationRun)
            .values(**values)
            .on_conflict_do_nothing(index_elements=["project_id", "input_hash"])
            .returning(ProjectContentEvaluationRun.id)
        )
        evaluation_id = session.scalar(statement)
        if evaluation_id is not None:
            evaluation = session.get(ProjectContentEvaluationRun, evaluation_id)
            assert evaluation is not None
            return evaluation, True

        evaluation = ProjectContentEvaluationRepository.find_by_project_and_input_hash(
            session, cast(UUID, values["project_id"]), str(values["input_hash"])
        )
        if evaluation is None:
            raise RuntimeError("Project content evaluation cache claim did not return a row")
        return evaluation, False

    @staticmethod
    def record_usage(
        session: Session,
        *,
        pipeline_run_id: UUID | None,
        evaluation_run_id: UUID,
        reused: bool,
    ) -> None:
        if pipeline_run_id is None:
            return
        existing = session.scalar(
            select(PipelineRunContentEvaluation)
            .where(PipelineRunContentEvaluation.pipeline_run_id == pipeline_run_id)
            .where(PipelineRunContentEvaluation.evaluation_run_id == evaluation_run_id)
            .limit(1)
        )
        if existing is None:
            session.add(
                PipelineRunContentEvaluation(
                    pipeline_run_id=pipeline_run_id,
                    evaluation_run_id=evaluation_run_id,
                    reused=reused,
                )
            )
