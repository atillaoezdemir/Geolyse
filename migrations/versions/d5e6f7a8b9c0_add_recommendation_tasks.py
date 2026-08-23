"""add recommendation tasks

Revision ID: d5e6f7a8b9c0
Revises: c4d5e6f7a8b9
"""

from __future__ import annotations

import hashlib
import uuid
from collections.abc import Sequence
from datetime import datetime

from alembic import op
import sqlalchemy as sa


revision: str = "d5e6f7a8b9c0"
down_revision: str | Sequence[str] | None = "c4d5e6f7a8b9"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "recommendation_tasks",
        sa.Column("project_id", sa.Uuid(), nullable=False),
        sa.Column("url_id", sa.Uuid(), nullable=False),
        sa.Column("evaluation_run_id", sa.Uuid(), nullable=True),
        sa.Column("source_fingerprint", sa.String(length=64), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("category", sa.String(length=100), nullable=True),
        sa.Column("priority", sa.String(length=16), server_default="medium", nullable=False),
        sa.Column("status", sa.String(length=16), server_default="open", nullable=False),
        sa.Column("is_current", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("dismissed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("dismissal_reason", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.Uuid(), nullable=True),
        sa.Column("updated_by", sa.Uuid(), nullable=True),
        sa.ForeignKeyConstraint(
            ["evaluation_run_id"], ["llm_page_evaluation_runs.id"], ondelete="SET NULL"
        ),
        sa.ForeignKeyConstraint(["project_id"], ["projects.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["url_id"], ["urls.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "project_id", "url_id", "source_fingerprint",
            name="uq_recommendation_tasks_source",
        ),
    )
    op.create_index("ix_recommendation_tasks_project_id", "recommendation_tasks", ["project_id"])
    op.create_index("ix_recommendation_tasks_url_id", "recommendation_tasks", ["url_id"])
    op.create_index(
        "ix_recommendation_tasks_evaluation_run_id",
        "recommendation_tasks",
        ["evaluation_run_id"],
    )
    op.create_index(
        "ix_recommendation_tasks_work_queue",
        "recommendation_tasks",
        ["project_id", "status", "priority", "is_current"],
    )
    _backfill_latest_recommendations()


def _backfill_latest_recommendations() -> None:
    connection = op.get_bind()
    rows = connection.execute(
        sa.text(
            """
            SELECT id, project_id, url_id, recommendations, gaps, created_at
            FROM llm_page_evaluation_runs
            WHERE status IN ('completed', 'partial')
            ORDER BY url_id, started_at DESC, created_at DESC
            """
        )
    ).mappings()
    seen_urls: set[object] = set()
    now = datetime.now()
    for row in rows:
        if row["url_id"] in seen_urls:
            continue
        seen_urls.add(row["url_id"])
        recommendations = row["recommendations"] or []
        gaps = row["gaps"] or []
        seen_fingerprints: set[str] = set()
        for index, raw_description in enumerate(recommendations):
            description = str(raw_description).strip()
            if not description:
                continue
            normalized = " ".join(description.casefold().split())
            fingerprint = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
            if fingerprint in seen_fingerprints:
                continue
            seen_fingerprints.add(fingerprint)
            connection.execute(
                sa.text(
                    """
                    INSERT INTO recommendation_tasks (
                        id, project_id, url_id, evaluation_run_id, source_fingerprint,
                        description, reason, priority, status, is_current,
                        created_at, updated_at
                    ) VALUES (
                        :id, :project_id, :url_id, :evaluation_run_id, :source_fingerprint,
                        :description, :reason, 'medium', 'open', true,
                        :created_at, :updated_at
                    )
                    """
                ),
                {
                    "id": uuid.uuid4(),
                    "project_id": row["project_id"],
                    "url_id": row["url_id"],
                    "evaluation_run_id": row["id"],
                    "source_fingerprint": fingerprint,
                    "description": description,
                    "reason": str(gaps[index]).strip() if index < len(gaps) else None,
                    "created_at": row["created_at"] or now,
                    "updated_at": now,
                },
            )


def downgrade() -> None:
    op.drop_index("ix_recommendation_tasks_work_queue", table_name="recommendation_tasks")
    op.drop_index("ix_recommendation_tasks_evaluation_run_id", table_name="recommendation_tasks")
    op.drop_index("ix_recommendation_tasks_url_id", table_name="recommendation_tasks")
    op.drop_index("ix_recommendation_tasks_project_id", table_name="recommendation_tasks")
    op.drop_table("recommendation_tasks")
