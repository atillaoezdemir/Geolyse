"""reconcile models and database schema

Revision ID: l3m4n5o6p7q8
Revises: k2f3a4b5c6d7
Create Date: 2026-08-23 00:00:00.000000
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql
from sqlalchemy.engine import Connection


revision: str = "l3m4n5o6p7q8"
down_revision: str | Sequence[str] | None = "k2f3a4b5c6d7"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    connection = op.get_bind()
    _run_safety_checks(connection)

    connection.execute(
        sa.text(
            """
            UPDATE projects
            SET keywords = COALESCE(keywords, '[]'::jsonb),
                data_sources = COALESCE(data_sources, '[]'::jsonb),
                created_at = COALESCE(
                    created_at,
                    updated_at,
                    CURRENT_TIMESTAMP AT TIME ZONE 'UTC'
                ),
                updated_at = COALESCE(
                    updated_at,
                    created_at,
                    CURRENT_TIMESTAMP AT TIME ZONE 'UTC'
                )
            WHERE keywords IS NULL
               OR data_sources IS NULL
               OR created_at IS NULL
               OR updated_at IS NULL
            """
        )
    )

    op.alter_column(
        "projects",
        "website_url",
        existing_type=sa.String(),
        type_=sa.Text(),
        existing_nullable=False,
    )
    op.alter_column(
        "projects",
        "keywords",
        existing_type=postgresql.JSONB(astext_type=sa.Text()),
        nullable=False,
    )
    op.alter_column(
        "projects",
        "data_sources",
        existing_type=postgresql.JSONB(astext_type=sa.Text()),
        nullable=False,
    )
    _make_project_timestamp_timezone_aware("created_at")
    _make_project_timestamp_timezone_aware("updated_at")

    op.alter_column(
        "urls",
        "project_id",
        existing_type=sa.UUID(),
        nullable=False,
    )
    op.create_foreign_key(
        "llm_derived_variables_source_step_run_id_fkey",
        "llm_derived_variables",
        "llm_step_runs",
        ["source_step_run_id"],
        ["id"],
        ondelete="SET NULL",
    )

    op.drop_table("google_maps_snapshots")
    op.drop_table("project_google_maps_sources")


def downgrade() -> None:
    op.create_table(
        "project_google_maps_sources",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("project_id", sa.UUID(), nullable=False),
        sa.Column("google_maps_url", sa.Text(), nullable=False),
        sa.Column("place_id", sa.String(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(
            ["project_id"],
            ["projects.id"],
            name="project_google_maps_sources_project_id_fkey",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "project_id",
            "google_maps_url",
            name="uq_project_google_maps_source_project_url",
        ),
    )
    op.create_table(
        "google_maps_snapshots",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("source_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(), nullable=True),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("rating", sa.Numeric(2, 1), nullable=True),
        sa.Column("review_count", sa.Integer(), nullable=True),
        sa.Column("website_url", sa.Text(), nullable=True),
        sa.Column("phone_number", sa.String(), nullable=True),
        sa.Column("raw_data", postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.Column(
            "scraped_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(), nullable=True),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.ForeignKeyConstraint(
            ["source_id"],
            ["project_google_maps_sources.id"],
            name="google_maps_snapshots_source_id_fkey",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
    )

    op.drop_constraint(
        "llm_derived_variables_source_step_run_id_fkey",
        "llm_derived_variables",
        type_="foreignkey",
    )
    op.alter_column(
        "urls",
        "project_id",
        existing_type=sa.UUID(),
        nullable=True,
    )

    _make_project_timestamp_naive("updated_at")
    _make_project_timestamp_naive("created_at")
    op.alter_column(
        "projects",
        "data_sources",
        existing_type=postgresql.JSONB(astext_type=sa.Text()),
        nullable=True,
    )
    op.alter_column(
        "projects",
        "keywords",
        existing_type=postgresql.JSONB(astext_type=sa.Text()),
        nullable=True,
    )
    op.alter_column(
        "projects",
        "website_url",
        existing_type=sa.Text(),
        type_=sa.String(),
        existing_nullable=False,
    )


def _run_safety_checks(connection: Connection) -> None:
    checks = (
        (
            "SELECT count(*) FROM google_maps_snapshots",
            "Google Maps snapshots still contain data",
        ),
        (
            "SELECT count(*) FROM project_google_maps_sources",
            "Google Maps sources still contain data",
        ),
        (
            "SELECT count(*) FROM urls WHERE project_id IS NULL",
            "URLs without a project must be assigned before project_id becomes required",
        ),
        (
            """
            SELECT count(*)
            FROM llm_derived_variables AS variable
            LEFT JOIN llm_step_runs AS step_run
                ON step_run.id = variable.source_step_run_id
            WHERE variable.source_step_run_id IS NOT NULL
              AND step_run.id IS NULL
            """,
            "Derived variables contain orphan source step-run references",
        ),
    )
    for query, message in checks:
        count = connection.execute(sa.text(query)).scalar_one()
        if count:
            raise RuntimeError(f"Refusing unsafe schema upgrade: {message} ({count} rows).")


def _make_project_timestamp_timezone_aware(column_name: str) -> None:
    op.alter_column(
        "projects",
        column_name,
        existing_type=sa.DateTime(),
        type_=sa.DateTime(timezone=True),
        nullable=False,
        postgresql_using=f"{column_name} AT TIME ZONE 'UTC'",
    )


def _make_project_timestamp_naive(column_name: str) -> None:
    op.alter_column(
        "projects",
        column_name,
        existing_type=sa.DateTime(timezone=True),
        type_=sa.DateTime(),
        nullable=True,
        postgresql_using=f"{column_name} AT TIME ZONE 'UTC'",
    )
