"""drop the unused LLM input tables

Revision ID: p7q8r9s0t1u2
Revises: o6p7q8r9s0t1
Create Date: 2026-08-27 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "p7q8r9s0t1u2"
down_revision: Union[str, Sequence[str], None] = "o6p7q8r9s0t1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# `llm_customer_inputs` and `llm_derived_variables` were built for a manual step-execution flow
# that never shipped: both tables stayed empty and no criterion ever declared a required input
# key. The endpoints and prompt context that read them are removed in the same change.
def upgrade() -> None:
    op.drop_table("llm_derived_variables")
    op.drop_table("llm_customer_inputs")


def downgrade() -> None:
    op.create_table(
        "llm_customer_inputs",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Uuid(),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("key", sa.String(length=255), nullable=False),
        sa.Column("value", sa.JSON(), nullable=False),
        *_audit_columns(),
        sa.UniqueConstraint(
            "project_id", "key", name="uq_llm_customer_inputs_project_id_key"
        ),
    )
    op.create_index(
        "ix_llm_customer_inputs_project_id", "llm_customer_inputs", ["project_id"]
    )
    op.create_table(
        "llm_derived_variables",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "project_id",
            sa.Uuid(),
            sa.ForeignKey("projects.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("key", sa.String(length=255), nullable=False),
        sa.Column("value", sa.JSON(), nullable=False),
        sa.Column(
            "source_step_run_id",
            sa.Uuid(),
            sa.ForeignKey("llm_step_runs.id", ondelete="SET NULL"),
            nullable=True,
        ),
        *_audit_columns(),
        sa.UniqueConstraint(
            "project_id", "key", name="uq_llm_derived_variables_project_id_key"
        ),
    )
    op.create_index(
        "ix_llm_derived_variables_project_id", "llm_derived_variables", ["project_id"]
    )


def _audit_columns() -> list[sa.Column[object]]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
    ]
