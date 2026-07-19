"""add llm evaluation tables

Revision ID: 8f0d8e7b9c10
Revises: 6f2c0e7f4a11
Create Date: 2026-06-23 14:30:00.000000
"""

from typing import Sequence, Union
from uuid import UUID
from datetime import datetime, timezone

from alembic import op
import sqlalchemy as sa


revision: str = "8f0d8e7b9c10"
down_revision: Union[str, Sequence[str], None] = "6f2c0e7f4a11"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    now = datetime.now(timezone.utc)

    op.create_table(
        "llm_customer_inputs",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("project_id", sa.UUID(), nullable=False),
        sa.Column("key", sa.String(length=255), nullable=False),
        sa.Column("value", sa.JSON(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("project_id", "key", name="uq_llm_customer_inputs_project_id_key"),
    )
    op.create_index(
        "ix_llm_customer_inputs_project_id",
        "llm_customer_inputs",
        ["project_id"],
        unique=False,
    )

    op.create_table(
        "llm_criteria",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("required_input_keys", sa.JSON(), nullable=False),
        sa.Column("expected_output_schema", sa.JSON(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code", name="uq_llm_criteria_code"),
    )

    op.create_table(
        "llm_step_runs",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("project_id", sa.UUID(), nullable=False),
        sa.Column("criterion_id", sa.UUID(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("resolved_context", sa.JSON(), nullable=False),
        sa.Column("error_message", sa.String(length=500), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["criterion_id"], ["llm_criteria.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_llm_step_runs_project_id", "llm_step_runs", ["project_id"], unique=False)
    op.create_index("ix_llm_step_runs_criterion_id", "llm_step_runs", ["criterion_id"], unique=False)

    op.create_table(
        "llm_derived_variables",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("project_id", sa.UUID(), nullable=False),
        sa.Column("key", sa.String(length=255), nullable=False),
        sa.Column("value", sa.JSON(), nullable=False),
        sa.Column("source_step_run_id", sa.UUID(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_step_run_id"], ["llm_step_runs.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("project_id", "key", name="uq_llm_derived_variables_project_id_key"),
    )
    op.create_index(
        "ix_llm_derived_variables_project_id",
        "llm_derived_variables",
        ["project_id"],
        unique=False,
    )
    op.create_index(
        "ix_llm_derived_variables_source_step_run_id",
        "llm_derived_variables",
        ["source_step_run_id"],
        unique=False,
    )

    op.create_table(
        "llm_step_results",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("step_run_id", sa.UUID(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["step_run_id"], ["llm_step_runs.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("step_run_id", name="uq_llm_step_results_step_run_id"),
    )
    op.create_index("ix_llm_step_results_step_run_id", "llm_step_results", ["step_run_id"], unique=False)

    op.bulk_insert(
        sa.table(
            "llm_criteria",
            sa.column("id", sa.UUID()),
            sa.column("code", sa.String()),
            sa.column("description", sa.Text()),
            sa.column("required_input_keys", sa.JSON()),
            sa.column("expected_output_schema", sa.JSON()),
            sa.column("is_active", sa.Boolean()),
            sa.column("created_at", sa.DateTime(timezone=True)),
            sa.column("updated_at", sa.DateTime(timezone=True)),
        ),
        [
            {
                "id": UUID("0c1f4a5e-9d5d-4a5c-bd0f-46d2a4bb1001"),
                "code": "coverage",
                "description": "Assess whether fetched URL content covers the project's target customer context.",
                "required_input_keys": ["target_location", "business_category", "target_customer", "special_context"],
                "expected_output_schema": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "summary": {"type": "string"},
                        "gaps": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["score", "summary", "gaps"],
                },
                "is_active": True,
                "created_at": now,
                "updated_at": now,
            },
            {
                "id": UUID("0c1f4a5e-9d5d-4a5c-bd0f-46d2a4bb1002"),
                "code": "uniqueness",
                "description": "Assess whether fetched URL content contains distinctive and non-generic claims.",
                "required_input_keys": ["business_category", "target_customer", "special_context"],
                "expected_output_schema": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "summary": {"type": "string"},
                        "distinctive_claims": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["score", "summary", "distinctive_claims"],
                },
                "is_active": True,
                "created_at": now,
                "updated_at": now,
            },
            {
                "id": UUID("0c1f4a5e-9d5d-4a5c-bd0f-46d2a4bb1003"),
                "code": "logical_correctness",
                "description": "Assess whether claims and page content are logically coherent.",
                "required_input_keys": ["business_category", "special_context"],
                "expected_output_schema": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "summary": {"type": "string"},
                        "issues": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["score", "summary", "issues"],
                },
                "is_active": True,
                "created_at": now,
                "updated_at": now,
            },
            {
                "id": UUID("0c1f4a5e-9d5d-4a5c-bd0f-46d2a4bb1004"),
                "code": "context_depth",
                "description": "Assess whether the fetched URL content provides sufficient contextual depth for the target audience.",
                "required_input_keys": ["target_location", "target_customer", "special_context"],
                "expected_output_schema": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "summary": {"type": "string"},
                        "depth_signals": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["score", "summary", "depth_signals"],
                },
                "is_active": True,
                "created_at": now,
                "updated_at": now,
            },
            {
                "id": UUID("0c1f4a5e-9d5d-4a5c-bd0f-46d2a4bb1005"),
                "code": "authority",
                "description": "Assess whether the fetched URL content exposes signals of expertise and authority.",
                "required_input_keys": ["business_category", "target_customer"],
                "expected_output_schema": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "summary": {"type": "string"},
                        "authority_signals": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["score", "summary", "authority_signals"],
                },
                "is_active": True,
                "created_at": now,
                "updated_at": now,
            },
            {
                "id": UUID("0c1f4a5e-9d5d-4a5c-bd0f-46d2a4bb1006"),
                "code": "citability",
                "description": "Assess whether the fetched URL content is specific and attributable enough to cite.",
                "required_input_keys": ["target_location", "business_category", "special_context"],
                "expected_output_schema": {
                    "type": "object",
                    "properties": {
                        "score": {"type": "number"},
                        "summary": {"type": "string"},
                        "citations": {"type": "array", "items": {"type": "string"}},
                    },
                    "required": ["score", "summary", "citations"],
                },
                "is_active": True,
                "created_at": now,
                "updated_at": now,
            },
        ],
    )


def downgrade() -> None:
    op.drop_index("ix_llm_step_results_step_run_id", table_name="llm_step_results")
    op.drop_table("llm_step_results")

    op.drop_index("ix_llm_derived_variables_source_step_run_id", table_name="llm_derived_variables")
    op.drop_index("ix_llm_derived_variables_project_id", table_name="llm_derived_variables")
    op.drop_table("llm_derived_variables")

    op.drop_index("ix_llm_step_runs_criterion_id", table_name="llm_step_runs")
    op.drop_index("ix_llm_step_runs_project_id", table_name="llm_step_runs")
    op.drop_table("llm_step_runs")

    op.drop_table("llm_criteria")

    op.drop_index("ix_llm_customer_inputs_project_id", table_name="llm_customer_inputs")
    op.drop_table("llm_customer_inputs")
