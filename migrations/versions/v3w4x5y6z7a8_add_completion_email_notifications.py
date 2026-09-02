"""add completion email notification tracking

Revision ID: v3w4x5y6z7a8
Revises: u2v3w4x5y6z7
Create Date: 2026-09-02 00:00:00.000000
"""

from __future__ import annotations

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "v3w4x5y6z7a8"
down_revision: Union[str, Sequence[str], None] = "u2v3w4x5y6z7"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("admin_users", sa.Column("email", sa.String(length=320), nullable=True))
    op.add_column(
        "pipeline_runs",
        sa.Column(
            "completion_notification_status",
            sa.String(length=32),
            nullable=False,
            server_default="NOT_REQUESTED",
        ),
    )
    op.add_column(
        "pipeline_runs",
        sa.Column(
            "completion_notification_attempts",
            sa.Integer(),
            nullable=False,
            server_default="0",
        ),
    )
    op.add_column(
        "pipeline_runs",
        sa.Column("completion_notification_lease_until", sa.DateTime(timezone=True)),
    )
    op.add_column(
        "pipeline_runs",
        sa.Column("completion_notification_sent_at", sa.DateTime(timezone=True)),
    )
    op.add_column(
        "pipeline_runs",
        sa.Column("completion_notification_last_error", sa.String(length=500)),
    )
    op.alter_column("pipeline_runs", "completion_notification_status", server_default=None)
    op.alter_column("pipeline_runs", "completion_notification_attempts", server_default=None)


def downgrade() -> None:
    op.drop_column("pipeline_runs", "completion_notification_last_error")
    op.drop_column("pipeline_runs", "completion_notification_sent_at")
    op.drop_column("pipeline_runs", "completion_notification_lease_until")
    op.drop_column("pipeline_runs", "completion_notification_attempts")
    op.drop_column("pipeline_runs", "completion_notification_status")
    op.drop_column("admin_users", "email")
