"""add benchmark member scopes, disciplines, and workspace presets

Revision ID: w4x5y6z7a8b9
Revises: v3w4x5y6z7a8
Create Date: 2026-09-03 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import UUID

revision: str = "w4x5y6z7a8b9"
down_revision: Union[str, Sequence[str], None] = "v3w4x5y6z7a8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("benchmark_clusters", sa.Column("discipline", sa.String(50), nullable=False, server_default="informatik"))
    for name, column in (
        ("website_url", sa.Text()), ("sitemap_url", sa.Text()),
        ("allowed_hosts", sa.JSON()), ("include_path_prefixes", sa.JSON()),
        ("exclude_path_prefixes", sa.JSON()), ("max_urls", sa.Integer()),
        ("max_depth", sa.Integer()), ("max_pdfs", sa.Integer()),
    ):
        op.add_column("benchmark_cluster_projects", sa.Column(name, column, nullable=True))

    op.execute("UPDATE benchmark_cluster_projects bcp SET website_url = p.website_url, sitemap_url = p.sitemap_url, allowed_hosts = p.allowed_hosts, include_path_prefixes = p.include_path_prefixes, exclude_path_prefixes = p.exclude_path_prefixes, max_urls = p.max_urls, max_depth = p.max_depth, max_pdfs = p.max_pdfs FROM projects p WHERE p.id = bcp.project_id")
    op.alter_column("benchmark_cluster_projects", "allowed_hosts", nullable=False, server_default=sa.text("'[]'::json"))
    op.alter_column("benchmark_cluster_projects", "include_path_prefixes", nullable=False, server_default=sa.text("'[]'::json"))
    op.alter_column("benchmark_cluster_projects", "exclude_path_prefixes", nullable=False, server_default=sa.text("'[]'::json"))

    op.create_table(
        "benchmark_presets",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("discipline", sa.String(50), nullable=False),
        sa.Column("category", sa.String(100), nullable=False, server_default="Workspace"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
    )
    op.create_table(
        "benchmark_preset_projects",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("preset_id", UUID(as_uuid=True), sa.ForeignKey("benchmark_presets.id", ondelete="CASCADE"), nullable=False),
        sa.Column("project_id", UUID(as_uuid=True), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("role", sa.String(50), nullable=False, server_default="competitor"),
        sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("website_url", sa.Text(), nullable=True), sa.Column("sitemap_url", sa.Text(), nullable=True),
        sa.Column("allowed_hosts", sa.JSON(), nullable=False, server_default=sa.text("'[]'::json")),
        sa.Column("include_path_prefixes", sa.JSON(), nullable=False, server_default=sa.text("'[]'::json")),
        sa.Column("exclude_path_prefixes", sa.JSON(), nullable=False, server_default=sa.text("'[]'::json")),
        sa.Column("max_urls", sa.Integer(), nullable=True), sa.Column("max_depth", sa.Integer(), nullable=True), sa.Column("max_pdfs", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("created_by", UUID(as_uuid=True), nullable=True), sa.Column("updated_by", UUID(as_uuid=True), nullable=True),
    )
    op.create_index("ix_benchmark_preset_projects_preset_id", "benchmark_preset_projects", ["preset_id"])
    op.create_index("ix_benchmark_preset_projects_project_id", "benchmark_preset_projects", ["project_id"])


def downgrade() -> None:
    op.drop_table("benchmark_preset_projects")
    op.drop_table("benchmark_presets")
    for name in ("max_pdfs", "max_depth", "max_urls", "exclude_path_prefixes", "include_path_prefixes", "allowed_hosts", "sitemap_url", "website_url"):
        op.drop_column("benchmark_cluster_projects", name)
    op.drop_column("benchmark_clusters", "discipline")
