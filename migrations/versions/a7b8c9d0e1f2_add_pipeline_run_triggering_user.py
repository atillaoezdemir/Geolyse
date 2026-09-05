"""associate pipeline runs with the user who triggered them

Revision ID: a7b8c9d0e1f2
Revises: a1b2c3d4e5f6
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "a7b8c9d0e1f2"
down_revision: Union[str, Sequence[str], None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("pipeline_runs", sa.Column("triggered_by_user_id", postgresql.UUID(as_uuid=True)))
    op.create_foreign_key(
        "fk_pipeline_runs_triggered_by_user", "pipeline_runs", "admin_users",
        ["triggered_by_user_id"], ["id"], ondelete="SET NULL",
    )
    op.create_index("ix_pipeline_runs_triggered_by_user_id", "pipeline_runs", ["triggered_by_user_id"])


def downgrade() -> None:
    op.drop_index("ix_pipeline_runs_triggered_by_user_id", table_name="pipeline_runs")
    op.drop_constraint("fk_pipeline_runs_triggered_by_user", "pipeline_runs", type_="foreignkey")
    op.drop_column("pipeline_runs", "triggered_by_user_id")
