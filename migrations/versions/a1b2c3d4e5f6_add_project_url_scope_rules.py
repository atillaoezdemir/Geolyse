"""add project URL scope rules

Revision ID: a1b2c3d4e5f6
Revises: z6a7b8c9d0e1
"""
from typing import Sequence, Union
import sqlalchemy as sa
from alembic import op

revision: str = "a1b2c3d4e5f6"
down_revision: Union[str, Sequence[str], None] = "z6a7b8c9d0e1"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.create_table(
        "project_url_scope_rules",
        sa.Column("id", sa.Uuid(), nullable=False), sa.Column("created_at", sa.DateTime(timezone=True), nullable=False), sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False), sa.Column("created_by", sa.Uuid(), nullable=True), sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.Column("project_id", sa.Uuid(), nullable=False), sa.Column("url", sa.Text(), nullable=False),
        sa.Column("rule_type", sa.Enum("include", "exclude", name="project_url_scope_rule_type_enum", native_enum=False), nullable=False),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"), sa.PrimaryKeyConstraint("id"), sa.UniqueConstraint("project_id", "url", name="uq_project_url_scope_rules_project_url"),
    )
    op.create_index("ix_project_url_scope_rules_project_id", "project_url_scope_rules", ["project_id"])

def downgrade() -> None:
    op.drop_index("ix_project_url_scope_rules_project_id", table_name="project_url_scope_rules")
    op.drop_table("project_url_scope_rules")
