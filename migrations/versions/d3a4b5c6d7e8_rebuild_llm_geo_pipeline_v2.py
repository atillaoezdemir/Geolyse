"""rebuild llm geo pipeline v2

Revision ID: d3a4b5c6d7e8
Revises: c3f7e4a1b6d3
Create Date: 2026-07-20 00:00:00.000000
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Sequence, Union
from uuid import NAMESPACE_URL, uuid5

import sqlalchemy as sa
from alembic import op

from packages.core.llm_pipeline.defaults import (
    CONTENT_TYPE_CRITERIA,
    CONTENT_TYPES,
    CRITERIA,
    STEPS,
)


revision: str = "d3a4b5c6d7e8"
down_revision: Union[str, Sequence[str], None] = "c3f7e4a1b6d3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("DROP TABLE IF EXISTS llm_step_results CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_step_runs CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_page_evaluation_runs CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_content_type_criteria CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_criterion_steps CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_content_types CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_criteria CASCADE")

    now = datetime.now(UTC)

    content_types = sa.table(
        "llm_content_types",
        *(_base_columns()
        + [
            sa.column("code", sa.String),
            sa.column("name", sa.String),
            sa.column("description", sa.Text),
            sa.column("sort_order", sa.Integer),
            sa.column("is_active", sa.Boolean),
        ]),
    )
    criteria = sa.table(
        "llm_criteria",
        *(_base_columns()
        + [
            sa.column("code", sa.String),
            sa.column("name", sa.String),
            sa.column("description", sa.Text),
            sa.column("sort_order", sa.Integer),
            sa.column("weight", sa.Float),
            sa.column("is_active", sa.Boolean),
        ]),
    )
    steps = sa.table(
        "llm_criterion_steps",
        *(_base_columns()
        + [
            sa.column("criterion_id", sa.Uuid),
            sa.column("code", sa.String),
            sa.column("name", sa.String),
            sa.column("description", sa.Text),
            sa.column("prompt_template", sa.Text),
            sa.column("input_keys", sa.JSON),
            sa.column("parser_code", sa.String),
            sa.column("depends_on_step_code", sa.String),
            sa.column("sort_order", sa.Integer),
            sa.column("is_active", sa.Boolean),
        ]),
    )
    mappings = sa.table(
        "llm_content_type_criteria",
        *(_base_columns()
        + [
            sa.column("content_type_id", sa.Uuid),
            sa.column("criterion_id", sa.Uuid),
            sa.column("sort_order", sa.Integer),
            sa.column("is_enabled", sa.Boolean),
        ]),
    )

    _create_tables()

    content_type_ids = {item.code: _seed_id("content_type", item.code) for item in CONTENT_TYPES}
    criterion_ids = {item.code: _seed_id("criterion", item.code) for item in CRITERIA}

    op.bulk_insert(
        content_types,
        [
            {
                "id": content_type_ids[item.code],
                "code": item.code,
                "name": item.name,
                "description": item.description,
                "sort_order": item.sort_order,
                "is_active": True,
                "created_at": now,
                "updated_at": now,
                "created_by": None,
                "updated_by": None,
            }
            for item in CONTENT_TYPES
        ],
    )
    op.bulk_insert(
        criteria,
        [
            {
                "id": criterion_ids[item.code],
                "code": item.code,
                "name": item.name,
                "description": item.description,
                "sort_order": item.sort_order,
                "weight": item.weight,
                "is_active": True,
                "created_at": now,
                "updated_at": now,
                "created_by": None,
                "updated_by": None,
            }
            for item in CRITERIA
        ],
    )
    op.bulk_insert(
        steps,
        [
            {
                "id": _seed_id("step", item.code),
                "criterion_id": criterion_ids[item.criterion_code] if item.criterion_code else None,
                "code": item.code,
                "name": item.name,
                "description": item.description,
                "prompt_template": item.prompt_template,
                "input_keys": item.input_keys,
                "parser_code": item.parser_code,
                "depends_on_step_code": item.depends_on_step_code,
                "sort_order": item.sort_order,
                "is_active": True,
                "created_at": now,
                "updated_at": now,
                "created_by": None,
                "updated_by": None,
            }
            for item in STEPS
        ],
    )

    mapping_rows = []
    for content_type_code, criterion_codes in CONTENT_TYPE_CRITERIA.items():
        for index, criterion_code in enumerate(criterion_codes):
            mapping_rows.append(
                {
                    "id": _seed_id("mapping", f"{content_type_code}:{criterion_code}"),
                    "content_type_id": content_type_ids[content_type_code],
                    "criterion_id": criterion_ids[criterion_code],
                    "sort_order": index * 10,
                    "is_enabled": True,
                    "created_at": now,
                    "updated_at": now,
                    "created_by": None,
                    "updated_by": None,
                }
            )
    op.bulk_insert(mappings, mapping_rows)


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS llm_step_results CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_step_runs CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_page_evaluation_runs CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_content_type_criteria CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_criterion_steps CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_content_types CASCADE")
    op.execute("DROP TABLE IF EXISTS llm_criteria CASCADE")


def _base_columns() -> list[sa.ColumnClause[object]]:
    return [
        sa.column("id", sa.Uuid),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
        sa.column("created_by", sa.Uuid),
        sa.column("updated_by", sa.Uuid),
    ]


def _seed_id(kind: str, code: str):
    return uuid5(NAMESPACE_URL, f"geolyse:llm:{kind}:{code}")


def _create_tables() -> None:
    op.create_table(
        "llm_content_types",
        _id_column(),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        *_audit_columns(),
        sa.UniqueConstraint("code", name="uq_llm_content_types_code"),
    )
    op.create_table(
        "llm_criteria",
        _id_column(),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("weight", sa.Float(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        *_audit_columns(),
        sa.UniqueConstraint("code", name="uq_llm_criteria_code"),
    )
    op.create_table(
        "llm_criterion_steps",
        _id_column(),
        sa.Column("criterion_id", sa.Uuid(), sa.ForeignKey("llm_criteria.id", ondelete="CASCADE"), nullable=True),
        sa.Column("code", sa.String(length=100), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("prompt_template", sa.Text(), nullable=False),
        sa.Column("input_keys", sa.JSON(), nullable=False),
        sa.Column("parser_code", sa.String(length=100), nullable=False),
        sa.Column("depends_on_step_code", sa.String(length=100), nullable=True),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        *_audit_columns(),
        sa.UniqueConstraint("code", name="uq_llm_criterion_steps_code"),
    )
    op.create_index(
        "ix_llm_criterion_steps_criterion_id",
        "llm_criterion_steps",
        ["criterion_id"],
    )
    op.create_table(
        "llm_content_type_criteria",
        _id_column(),
        sa.Column("content_type_id", sa.Uuid(), sa.ForeignKey("llm_content_types.id", ondelete="CASCADE"), nullable=False),
        sa.Column("criterion_id", sa.Uuid(), sa.ForeignKey("llm_criteria.id", ondelete="CASCADE"), nullable=False),
        sa.Column("sort_order", sa.Integer(), nullable=False),
        sa.Column("is_enabled", sa.Boolean(), nullable=False),
        *_audit_columns(),
        sa.UniqueConstraint(
            "content_type_id",
            "criterion_id",
            name="uq_llm_content_type_criteria_pair",
        ),
    )
    op.create_index(
        "ix_llm_content_type_criteria_content_type_id",
        "llm_content_type_criteria",
        ["content_type_id"],
    )
    op.create_index(
        "ix_llm_content_type_criteria_criterion_id",
        "llm_content_type_criteria",
        ["criterion_id"],
    )
    op.create_table(
        "llm_page_evaluation_runs",
        _id_column(),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("url_id", sa.Uuid(), sa.ForeignKey("urls.id", ondelete="CASCADE"), nullable=False),
        sa.Column("content_type_id", sa.Uuid(), sa.ForeignKey("llm_content_types.id", ondelete="SET NULL"), nullable=True),
        sa.Column("page_url", sa.Text(), nullable=False),
        sa.Column("content_snapshot", sa.Text(), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("model", sa.String(length=100), nullable=False),
        sa.Column("trigger_source", sa.String(length=100), nullable=False),
        sa.Column("final_score", sa.Float(), nullable=True),
        sa.Column("final_score_max", sa.Float(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("gaps", sa.JSON(), nullable=False),
        sa.Column("recommendations", sa.JSON(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        *_audit_columns(),
    )
    op.create_index(
        "ix_llm_page_evaluation_runs_project_id",
        "llm_page_evaluation_runs",
        ["project_id"],
    )
    op.create_index("ix_llm_page_evaluation_runs_url_id", "llm_page_evaluation_runs", ["url_id"])
    op.create_index(
        "ix_llm_page_evaluation_runs_content_type_id",
        "llm_page_evaluation_runs",
        ["content_type_id"],
    )
    op.create_table(
        "llm_step_runs",
        _id_column(),
        sa.Column(
            "page_evaluation_run_id",
            sa.Uuid(),
            sa.ForeignKey("llm_page_evaluation_runs.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("project_id", sa.Uuid(), sa.ForeignKey("projects.id", ondelete="CASCADE"), nullable=False),
        sa.Column("url_id", sa.Uuid(), sa.ForeignKey("urls.id", ondelete="CASCADE"), nullable=False),
        sa.Column("content_type_id", sa.Uuid(), sa.ForeignKey("llm_content_types.id", ondelete="SET NULL"), nullable=True),
        sa.Column("criterion_id", sa.Uuid(), sa.ForeignKey("llm_criteria.id", ondelete="SET NULL"), nullable=True),
        sa.Column("step_id", sa.Uuid(), sa.ForeignKey("llm_criterion_steps.id", ondelete="CASCADE"), nullable=False),
        sa.Column("parent_step_run_id", sa.Uuid(), sa.ForeignKey("llm_step_runs.id", ondelete="CASCADE"), nullable=True),
        sa.Column("page_url", sa.Text(), nullable=False),
        sa.Column("step_code", sa.String(length=100), nullable=False),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("provider", sa.String(length=100), nullable=False),
        sa.Column("model", sa.String(length=100), nullable=False),
        sa.Column("input_payload", sa.JSON(), nullable=False),
        sa.Column("prompt_template", sa.Text(), nullable=False),
        sa.Column("rendered_prompt", sa.Text(), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        *_audit_columns(),
    )
    for column in [
        "page_evaluation_run_id",
        "project_id",
        "url_id",
        "content_type_id",
        "criterion_id",
        "step_id",
        "parent_step_run_id",
    ]:
        op.create_index(f"ix_llm_step_runs_{column}", "llm_step_runs", [column])
    op.create_table(
        "llm_step_results",
        _id_column(),
        sa.Column("step_run_id", sa.Uuid(), sa.ForeignKey("llm_step_runs.id", ondelete="CASCADE"), nullable=False),
        sa.Column("raw_response", sa.Text(), nullable=False),
        sa.Column("parsed_output", sa.JSON(), nullable=False),
        sa.Column("parse_status", sa.String(length=32), nullable=False),
        sa.Column("score", sa.Float(), nullable=True),
        sa.Column("score_max", sa.Float(), nullable=True),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("gaps", sa.JSON(), nullable=False),
        sa.Column("recommendations", sa.JSON(), nullable=False),
        *_audit_columns(),
        sa.UniqueConstraint("step_run_id", name="uq_llm_step_results_step_run_id"),
    )
    op.create_index("ix_llm_step_results_step_run_id", "llm_step_results", ["step_run_id"])


def _id_column() -> sa.Column[object]:
    return sa.Column("id", sa.Uuid(), primary_key=True, nullable=False)


def _audit_columns() -> list[sa.Column[object]]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
    ]
