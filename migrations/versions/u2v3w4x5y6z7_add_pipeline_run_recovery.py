"""add pipeline run concurrency and recovery fields

Revision ID: u2v3w4x5y6z7
Revises: t1u2v3w4x5y6
Create Date: 2026-08-31 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "u2v3w4x5y6z7"
down_revision: Union[str, Sequence[str], None] = "t1u2v3w4x5y6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


ACTIVE_STATUS_SQL = "'PENDING_SUBMISSION', 'QUEUED', 'RUNNING', 'CANCELLING'"


def upgrade() -> None:
    connection = op.get_bind()
    duplicates = connection.execute(
        sa.text(
            """
            SELECT project_id,
                   CASE WHEN pipeline_name = 'geolyse-pipeline-flow'
                        THEN 'project-analysis' ELSE pipeline_name END AS canonical_pipeline,
                   COUNT(*) AS active_count
            FROM pipeline_runs
            WHERE status IN ('QUEUED', 'RUNNING')
            GROUP BY project_id, canonical_pipeline
            HAVING COUNT(*) > 1
            """
        )
    ).fetchall()
    if duplicates:
        summary = ", ".join(
            f"project={row.project_id} pipeline={row.canonical_pipeline} count={row.active_count}"
            for row in duplicates
        )
        raise RuntimeError(
            "Cannot add active pipeline-run uniqueness while duplicate active runs exist: "
            + summary
        )

    op.alter_column(
        "pipeline_runs",
        "status",
        existing_type=sa.String(length=9),
        type_=sa.String(length=32),
        existing_nullable=False,
    )
    op.execute(
        "UPDATE pipeline_runs SET pipeline_name = 'project-analysis' "
        "WHERE pipeline_name = 'geolyse-pipeline-flow'"
    )

    op.add_column("pipeline_runs", sa.Column("idempotency_key", sa.String(128)))
    op.add_column(
        "pipeline_runs",
        sa.Column("submission_attempts", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column("pipeline_runs", sa.Column("next_submission_at", sa.DateTime(timezone=True)))
    op.add_column("pipeline_runs", sa.Column("submission_lease_until", sa.DateTime(timezone=True)))

    op.add_column("pipeline_runs", sa.Column("root_run_id", sa.UUID(), nullable=True))
    op.add_column("pipeline_runs", sa.Column("retry_of_run_id", sa.UUID()))
    op.add_column(
        "pipeline_runs",
        sa.Column("attempt_number", sa.Integer(), nullable=False, server_default="1"),
    )
    op.execute("UPDATE pipeline_runs SET root_run_id = id")
    op.alter_column("pipeline_runs", "root_run_id", nullable=False)
    op.create_foreign_key(
        "pipeline_runs_root_run_id_fkey",
        "pipeline_runs",
        "pipeline_runs",
        ["root_run_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "pipeline_runs_retry_of_run_id_fkey",
        "pipeline_runs",
        "pipeline_runs",
        ["retry_of_run_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.add_column("pipeline_runs", sa.Column("heartbeat_at", sa.DateTime(timezone=True)))
    op.add_column("pipeline_runs", sa.Column("last_prefect_state", sa.String(32)))
    op.add_column("pipeline_runs", sa.Column("last_prefect_state_at", sa.DateTime(timezone=True)))
    op.add_column("pipeline_runs", sa.Column("last_reconciled_at", sa.DateTime(timezone=True)))
    op.add_column(
        "pipeline_runs",
        sa.Column("reconcile_failures", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "pipeline_runs",
        sa.Column("stale_observations", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column("pipeline_runs", sa.Column("reconcile_lease_until", sa.DateTime(timezone=True)))

    op.add_column(
        "pipeline_runs", sa.Column("cancellation_requested_at", sa.DateTime(timezone=True))
    )
    op.add_column("pipeline_runs", sa.Column("cancellation_reason", sa.String(32)))
    op.add_column("pipeline_runs", sa.Column("failure_code", sa.String(64)))
    op.add_column(
        "pipeline_runs",
        sa.Column("retryable", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.add_column("pipeline_runs", sa.Column("retry_not_before", sa.DateTime(timezone=True)))

    op.create_check_constraint(
        "ck_pipeline_runs_attempt_number", "pipeline_runs", "attempt_number >= 1"
    )
    op.create_check_constraint(
        "ck_pipeline_runs_submission_attempts", "pipeline_runs", "submission_attempts >= 0"
    )
    op.create_index(
        "uq_pipeline_runs_active_project_pipeline",
        "pipeline_runs",
        ["project_id", "pipeline_name"],
        unique=True,
        postgresql_where=sa.text(f"status IN ({ACTIVE_STATUS_SQL})"),
    )
    op.create_index(
        "uq_pipeline_runs_request_idempotency",
        "pipeline_runs",
        ["project_id", "pipeline_name", "idempotency_key"],
        unique=True,
        postgresql_where=sa.text("idempotency_key IS NOT NULL"),
    )
    op.create_index(
        "uq_pipeline_runs_prefect_flow_run_id",
        "pipeline_runs",
        ["prefect_flow_run_id"],
        unique=True,
        postgresql_where=sa.text("prefect_flow_run_id IS NOT NULL"),
    )
    op.create_index(
        "uq_pipeline_runs_retry_of",
        "pipeline_runs",
        ["retry_of_run_id"],
        unique=True,
        postgresql_where=sa.text("retry_of_run_id IS NOT NULL"),
    )
    op.create_index(
        "ix_pipeline_runs_submission_due",
        "pipeline_runs",
        ["status", "next_submission_at"],
    )
    op.create_index(
        "ix_pipeline_runs_heartbeat", "pipeline_runs", ["status", "heartbeat_at"]
    )
    op.create_index(
        "ix_pipeline_runs_reconcile_due",
        "pipeline_runs",
        ["status", "reconcile_lease_until"],
    )


def downgrade() -> None:
    connection = op.get_bind()

    unsupported_count = connection.scalar(
        sa.text(
            "SELECT COUNT(*) FROM pipeline_runs "
            "WHERE status IN ('PENDING_SUBMISSION', 'CANCELLING')"
        )
    )
    if unsupported_count:
        raise RuntimeError(
            "Cannot downgrade while PENDING_SUBMISSION or CANCELLING pipeline runs exist"
        )

    # Indexes
    for index_name in (
        "ix_pipeline_runs_reconcile_due",
        "ix_pipeline_runs_heartbeat",
        "ix_pipeline_runs_submission_due",
        "uq_pipeline_runs_retry_of",
        "uq_pipeline_runs_prefect_flow_run_id",
        "uq_pipeline_runs_request_idempotency",
        "uq_pipeline_runs_active_project_pipeline",
    ):
        op.execute(sa.text(f'DROP INDEX IF EXISTS "{index_name}"'))

    # Check constraints
    for constraint_name in (
        "ck_pipeline_runs_submission_attempts",
        "ck_pipeline_runs_attempt_number",
    ):
        op.execute(
            sa.text(
                f'ALTER TABLE pipeline_runs '
                f'DROP CONSTRAINT IF EXISTS "{constraint_name}"'
            )
        )

    # Foreign keys
    for constraint_name in (
        "pipeline_runs_retry_of_run_id_fkey",
        "pipeline_runs_root_run_id_fkey",
    ):
        op.execute(
            sa.text(
                f'ALTER TABLE pipeline_runs '
                f'DROP CONSTRAINT IF EXISTS "{constraint_name}"'
            )
        )

    # Columns
    for column_name in (
        "retry_not_before",
        "retryable",
        "failure_code",
        "cancellation_reason",
        "cancellation_requested_at",
        "reconcile_lease_until",
        "reconcile_failures",
        "stale_observations",
        "last_reconciled_at",
        "last_prefect_state_at",
        "last_prefect_state",
        "heartbeat_at",
        "attempt_number",
        "retry_of_run_id",
        "root_run_id",
        "submission_lease_until",
        "next_submission_at",
        "submission_attempts",
        "idempotency_key",
    ):
        op.execute(
            sa.text(
                f'ALTER TABLE pipeline_runs '
                f'DROP COLUMN IF EXISTS "{column_name}"'
            )
        )

    op.alter_column(
        "pipeline_runs",
        "status",
        existing_type=sa.String(length=32),
        type_=sa.String(length=9),
        existing_nullable=False,
    )
