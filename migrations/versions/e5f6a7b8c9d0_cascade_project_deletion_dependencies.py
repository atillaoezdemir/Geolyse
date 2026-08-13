"""cascade project deletion dependencies

Revision ID: e5f6a7b8c9d0
Revises: d3a4b5c6d7e8
Create Date: 2026-08-10 00:00:00.000000
"""

from typing import Sequence, Union

from alembic import op


revision: str = "e5f6a7b8c9d0"
down_revision: Union[str, Sequence[str], None] = "d3a4b5c6d7e8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    _replace_fk("crawl_runs", "crawl_runs_project_id_fkey", ["project_id"], "projects", "CASCADE")
    _replace_fk("pipeline_runs", "pipeline_runs_project_id_fkey", ["project_id"], "projects", "CASCADE")
    _replace_fk(
        "project_google_maps_sources",
        "project_google_maps_sources_project_id_fkey",
        ["project_id"],
        "projects",
        "CASCADE",
    )
    _replace_fk(
        "google_maps_snapshots",
        "google_maps_snapshots_source_id_fkey",
        ["source_id"],
        "project_google_maps_sources",
        "CASCADE",
    )


def downgrade() -> None:
    _replace_fk("crawl_runs", "crawl_runs_project_id_fkey", ["project_id"], "projects", "SET NULL")
    _replace_fk("pipeline_runs", "pipeline_runs_project_id_fkey", ["project_id"], "projects", "SET NULL")
    _replace_fk(
        "project_google_maps_sources",
        "project_google_maps_sources_project_id_fkey",
        ["project_id"],
        "projects",
        None,
    )
    _replace_fk(
        "google_maps_snapshots",
        "google_maps_snapshots_source_id_fkey",
        ["source_id"],
        "project_google_maps_sources",
        None,
    )


def _replace_fk(
    table_name: str,
    constraint_name: str,
    local_columns: list[str],
    remote_table: str,
    ondelete: str | None,
) -> None:
    op.drop_constraint(constraint_name, table_name, type_="foreignkey")
    op.create_foreign_key(
        constraint_name,
        table_name,
        remote_table,
        local_columns,
        ["id"],
        ondelete=ondelete,
    )
