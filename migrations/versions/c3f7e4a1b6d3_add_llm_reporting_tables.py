"""add llm reporting tables

Revision ID: c3f7e4a1b6d3
Revises: f1a2b3c4d5e6
Create Date: 2026-07-20 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op


revision: str = "c3f7e4a1b6d3"
down_revision: Union[str, Sequence[str], None] = "f1a2b3c4d5e6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS llm_criteria (
            id UUID PRIMARY KEY,
            code VARCHAR(100) NOT NULL,
            description TEXT NOT NULL,
            required_input_keys JSON NOT NULL,
            expected_output_schema JSON NOT NULL,
            is_active BOOLEAN NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL,
            created_by UUID,
            updated_by UUID,
            CONSTRAINT uq_llm_criteria_code UNIQUE (code)
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS llm_step_runs (
            id UUID PRIMARY KEY,
            project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
            criterion_id UUID NOT NULL REFERENCES llm_criteria(id) ON DELETE RESTRICT,
            status VARCHAR(32) NOT NULL,
            provider VARCHAR(100) NOT NULL,
            resolved_context JSON NOT NULL,
            error_message VARCHAR(500),
            started_at TIMESTAMP WITH TIME ZONE NOT NULL,
            finished_at TIMESTAMP WITH TIME ZONE,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL,
            created_by UUID,
            updated_by UUID,
            mode VARCHAR(32) NOT NULL,
            parent_step_run_id UUID REFERENCES llm_step_runs(id) ON DELETE CASCADE,
            page_url VARCHAR(2048)
        )
        """
    )
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS llm_step_results (
            id UUID PRIMARY KEY,
            step_run_id UUID NOT NULL REFERENCES llm_step_runs(id) ON DELETE CASCADE,
            payload JSON NOT NULL,
            summary TEXT,
            created_at TIMESTAMP WITH TIME ZONE NOT NULL,
            updated_at TIMESTAMP WITH TIME ZONE NOT NULL,
            created_by UUID,
            updated_by UUID,
            score DOUBLE PRECISION,
            structured_output JSON,
            CONSTRAINT uq_llm_step_results_step_run_id UNIQUE (step_run_id)
        )
        """
    )
    op.execute("CREATE INDEX IF NOT EXISTS ix_llm_step_runs_project_id ON llm_step_runs (project_id)")
    op.execute("CREATE INDEX IF NOT EXISTS ix_llm_step_runs_criterion_id ON llm_step_runs (criterion_id)")
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_llm_step_runs_parent_step_run_id "
        "ON llm_step_runs (parent_step_run_id)"
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_llm_step_results_step_run_id "
        "ON llm_step_results (step_run_id)"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_llm_step_results_step_run_id")
    op.execute("DROP INDEX IF EXISTS ix_llm_step_runs_parent_step_run_id")
    op.execute("DROP INDEX IF EXISTS ix_llm_step_runs_criterion_id")
    op.execute("DROP INDEX IF EXISTS ix_llm_step_runs_project_id")
    op.execute("DROP TABLE IF EXISTS llm_step_results")
    op.execute("DROP TABLE IF EXISTS llm_step_runs")
    op.execute("DROP TABLE IF EXISTS llm_criteria")
