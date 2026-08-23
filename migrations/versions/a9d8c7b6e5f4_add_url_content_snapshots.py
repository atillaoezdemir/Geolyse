"""add versioned URL content snapshots

Revision ID: a9d8c7b6e5f4
Revises: c7d8e9f0a1b2
Create Date: 2026-08-22 00:00:00.000000
"""

from datetime import datetime, timezone
from typing import Sequence, Union
from uuid import uuid4

from alembic import op
import sqlalchemy as sa


revision: str = "a9d8c7b6e5f4"
down_revision: Union[str, Sequence[str], None] = "c7d8e9f0a1b2"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "url_content_snapshots",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("url_id", sa.UUID(), nullable=False),
        sa.Column("raw_html", sa.Text(), nullable=True),
        sa.Column("text_content", sa.Text(), nullable=True),
        sa.Column("h1", sa.Text(), nullable=True),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("source_hash", sa.String(length=64), nullable=True),
        sa.Column("final_url", sa.Text(), nullable=True),
        sa.Column("status_code", sa.Integer(), nullable=True),
        sa.Column("content_type", sa.String(length=255), nullable=True),
        sa.Column("content_length", sa.Integer(), nullable=True),
        sa.Column("etag", sa.String(length=512), nullable=True),
        sa.Column("last_modified", sa.String(length=512), nullable=True),
        sa.Column("extractor_version", sa.String(length=100), nullable=False),
        sa.Column("is_complete", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["url_id"], ["urls.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("url_id", "source_hash", name="uq_url_content_snapshots_url_id_hash"),
    )
    op.create_index("ix_url_content_snapshots_url_id", "url_content_snapshots", ["url_id"])
    op.create_index(
        "ix_url_content_snapshots_fetched_at", "url_content_snapshots", ["fetched_at"]
    )

    bind = op.get_bind()
    legacy_rows = bind.execute(
        sa.text(
            "SELECT id, h1, first_500_words, last_crawled FROM urls "
            "WHERE h1 IS NOT NULL OR first_500_words IS NOT NULL"
        )
    ).mappings()
    now = datetime.now(timezone.utc)
    for row in legacy_rows:
        bind.execute(
            sa.text(
                "INSERT INTO url_content_snapshots "
                "(id, url_id, text_content, h1, extractor_version, is_complete, fetched_at, "
                "created_at, updated_at) "
                "VALUES (:id, :url_id, :text_content, :h1, :extractor_version, false, "
                ":fetched_at, :created_at, :updated_at)"
            ),
            {
                "id": uuid4(),
                "url_id": row["id"],
                "text_content": row["first_500_words"],
                "h1": row["h1"],
                "extractor_version": "legacy-url-preview",
                "fetched_at": row["last_crawled"],
                "created_at": now,
                "updated_at": now,
            },
        )

    op.drop_column("urls", "first_500_words")
    op.drop_column("urls", "h1")


def downgrade() -> None:
    op.add_column("urls", sa.Column("h1", sa.Text(), nullable=True))
    op.add_column("urls", sa.Column("first_500_words", sa.Text(), nullable=True))
    op.execute(
        """
        UPDATE urls
        SET h1 = (
                SELECT h1 FROM url_content_snapshots snapshots
                WHERE snapshots.url_id = urls.id
                ORDER BY snapshots.fetched_at DESC NULLS LAST, snapshots.created_at DESC
                LIMIT 1
            ),
            first_500_words = (
                SELECT text_content FROM url_content_snapshots snapshots
                WHERE snapshots.url_id = urls.id
                ORDER BY snapshots.fetched_at DESC NULLS LAST, snapshots.created_at DESC
                LIMIT 1
            )
        """
    )
    op.drop_index("ix_url_content_snapshots_fetched_at", table_name="url_content_snapshots")
    op.drop_index("ix_url_content_snapshots_url_id", table_name="url_content_snapshots")
    op.drop_table("url_content_snapshots")
