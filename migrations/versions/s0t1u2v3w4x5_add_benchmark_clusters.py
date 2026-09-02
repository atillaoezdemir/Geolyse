"""add benchmark clusters and page matches

Revision ID: s0t1u2v3w4x5
Revises: r9s0t1u2v3w4
Create Date: 2026-09-02 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "s0t1u2v3w4x5"
down_revision: Union[str, Sequence[str], None] = "r9s0t1u2v3w4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # 1. benchmark_clusters
    op.create_table(
        "benchmark_clusters",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("preset_key", sa.String(100), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
    )

    # 2. benchmark_cluster_projects
    op.create_table(
        "benchmark_cluster_projects",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("cluster_id", UUID(as_uuid=True), sa.ForeignKey("benchmark_clusters.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", UUID(as_uuid=True), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(50), nullable=False, server_default="competitor"),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
    )
    op.create_index("ix_benchmark_cluster_projects_cluster_id", "benchmark_cluster_projects", ["cluster_id"])
    op.create_index("ix_benchmark_cluster_projects_project_id", "benchmark_cluster_projects", ["project_id"])

    # 3. benchmark_page_matches
    op.create_table(
        "benchmark_page_matches",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("cluster_id", UUID(as_uuid=True), sa.ForeignKey("benchmark_clusters.id", ondelete="CASCADE"), nullable=False),
        sa.Column("primary_page_id", UUID(as_uuid=True), sa.ForeignKey("urls.id", ondelete="CASCADE"), nullable=False),
        sa.Column("competitor_page_id", UUID(as_uuid=True), sa.ForeignKey("urls.id", ondelete="CASCADE"), nullable=False),
        sa.Column("match_type", sa.String(50), nullable=False, server_default="auto_content_type"),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
    )
    op.create_index("ix_benchmark_page_matches_cluster_id", "benchmark_page_matches", ["cluster_id"])
    op.create_index("ix_benchmark_page_matches_primary_page_id", "benchmark_page_matches", ["primary_page_id"])
    op.create_index("ix_benchmark_page_matches_competitor_page_id", "benchmark_page_matches", ["competitor_page_id"])


def downgrade() -> None:
    op.drop_table("benchmark_page_matches")
    op.drop_table("benchmark_cluster_projects")
    op.drop_table("benchmark_clusters")
