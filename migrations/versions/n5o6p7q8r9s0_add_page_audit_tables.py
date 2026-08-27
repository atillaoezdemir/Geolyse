"""add rule-based page audit tables

Revision ID: n5o6p7q8r9s0
Revises: m4n5o6p7q8r9
Create Date: 2026-08-27 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "n5o6p7q8r9s0"
down_revision: Union[str, Sequence[str], None] = "m4n5o6p7q8r9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# Earlier tables with these names were created outside Alembic by an experiment that was never
# merged, so they exist in some databases with a schema no migration describes. They are dropped
# first to put every environment on the same tracked schema.
LEGACY_TABLES = ("page_signals", "page_audit_runs", "page_language_relations")


def upgrade() -> None:
    for table in LEGACY_TABLES:
        op.execute(sa.text(f'DROP TABLE IF EXISTS "{table}" CASCADE'))

    op.create_table(
        "page_audit_runs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "url_id",
            sa.Uuid(),
            sa.ForeignKey("urls.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "url_content_snapshot_id",
            sa.Uuid(),
            sa.ForeignKey("url_content_snapshots.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column(
            "pipeline_run_id",
            sa.Uuid(),
            sa.ForeignKey("pipeline_runs.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("audit_version", sa.String(length=32), nullable=False),
        sa.Column("declared_language", sa.String(length=32), nullable=True),
        sa.Column("detected_language", sa.String(length=32), nullable=True),
        sa.Column("language_confidence", sa.Float(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("failure_summary", sa.Text(), nullable=True),
        *_audit_columns(),
        sa.UniqueConstraint(
            "url_content_snapshot_id",
            "audit_version",
            name="uq_page_audit_runs_snapshot_version",
        ),
    )
    op.create_index("ix_page_audit_runs_url_id", "page_audit_runs", ["url_id"])
    op.create_index(
        "ix_page_audit_runs_url_content_snapshot_id",
        "page_audit_runs",
        ["url_content_snapshot_id"],
    )
    op.create_index("ix_page_audit_runs_pipeline_run_id", "page_audit_runs", ["pipeline_run_id"])
    op.create_index("ix_page_audit_runs_audit_version", "page_audit_runs", ["audit_version"])

    op.create_table(
        "page_signals",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "audit_run_id",
            sa.Uuid(),
            sa.ForeignKey("page_audit_runs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("signal_key", sa.String(length=100), nullable=False),
        sa.Column("instance_key", sa.String(length=255), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("detector", sa.String(length=100), nullable=False),
        sa.Column("detector_version", sa.String(length=32), nullable=False),
        sa.Column("source", sa.String(length=100), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("evidence_type", sa.String(length=100), nullable=True),
        sa.Column("evidence_path", sa.String(length=512), nullable=True),
        sa.Column("evidence_excerpt", sa.Text(), nullable=True),
        sa.Column("details", sa.JSON(), nullable=False),
        sa.Column("fingerprint", sa.String(length=64), nullable=False),
        *_audit_columns(),
        sa.UniqueConstraint(
            "audit_run_id",
            "signal_key",
            "instance_key",
            name="uq_page_signals_run_key_instance",
        ),
    )
    op.create_index("ix_page_signals_audit_run_id", "page_signals", ["audit_run_id"])
    op.create_index("ix_page_signals_signal_key", "page_signals", ["signal_key"])
    op.create_index("ix_page_signals_status", "page_signals", ["status"])
    op.create_index("ix_page_signals_fingerprint", "page_signals", ["fingerprint"])


def downgrade() -> None:
    op.drop_table("page_signals")
    op.drop_table("page_audit_runs")


def _audit_columns() -> list[sa.Column[object]]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
    ]
