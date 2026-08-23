"""add versioned PDF content snapshots

Revision ID: b2c3d4e5f6a7
Revises: a9d8c7b6e5f4
Create Date: 2026-08-22 00:00:00.000000
"""

from datetime import datetime, timezone
from typing import Sequence, Union
from uuid import uuid4

from alembic import op
import sqlalchemy as sa


revision: str = "b2c3d4e5f6a7"
down_revision: Union[str, Sequence[str], None] = "a9d8c7b6e5f4"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "pdf_documents",
        sa.Column("status", sa.String(length=20), nullable=False, server_default="pending"),
    )
    op.add_column(
        "pdf_documents",
        sa.Column("retry_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column("pdf_documents", sa.Column("last_checked_at", sa.DateTime(timezone=True)))

    op.create_table(
        "pdf_document_sources",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("pdf_document_id", sa.UUID(), nullable=False),
        sa.Column("source_page_id", sa.UUID(), nullable=False),
        sa.Column("anchor_text", sa.Text(), nullable=True),
        sa.Column("first_seen_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["pdf_document_id"], ["pdf_documents.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["source_page_id"], ["urls.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "pdf_document_id",
            "source_page_id",
            name="uq_pdf_document_sources_document_page",
        ),
    )
    op.create_index(
        "ix_pdf_document_sources_pdf_document_id",
        "pdf_document_sources",
        ["pdf_document_id"],
    )
    op.create_index(
        "ix_pdf_document_sources_source_page_id",
        "pdf_document_sources",
        ["source_page_id"],
    )

    op.create_table(
        "pdf_content_snapshots",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("pdf_document_id", sa.UUID(), nullable=False),
        sa.Column("content_hash", sa.String(length=64), nullable=True),
        sa.Column("markdown_content", sa.Text(), nullable=True),
        sa.Column("text_content", sa.Text(), nullable=True),
        sa.Column("title", sa.Text(), nullable=True),
        sa.Column("file_name", sa.String(length=512), nullable=True),
        sa.Column("pdf_type", sa.String(length=50), nullable=True),
        sa.Column("page_count", sa.Integer(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("pages_needing_ocr", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("pages_with_tables", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("pages_with_columns", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("is_complex_layout", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("has_encoding_issues", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("final_url", sa.Text(), nullable=True),
        sa.Column("status_code", sa.Integer(), nullable=True),
        sa.Column("content_type", sa.String(length=255), nullable=True),
        sa.Column("content_length", sa.Integer(), nullable=True),
        sa.Column("extractor_version", sa.String(length=100), nullable=False),
        sa.Column("is_complete", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=True),
        sa.Column("updated_by", sa.UUID(), nullable=True),
        sa.ForeignKeyConstraint(["pdf_document_id"], ["pdf_documents.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "pdf_document_id",
            "content_hash",
            name="uq_pdf_content_snapshots_document_hash",
        ),
    )
    op.create_index(
        "ix_pdf_content_snapshots_pdf_document_id",
        "pdf_content_snapshots",
        ["pdf_document_id"],
    )

    bind = op.get_bind()
    now = datetime.now(timezone.utc)
    legacy_rows = bind.execute(
        sa.text(
            "SELECT id, source_page_id, anchor_text, pdf_url, file_name, status_code, "
            "content_type, content_length, content_hash, title, extracted_text, "
            "first_500_words, error, fetched_at FROM pdf_documents"
        )
    ).mappings().all()
    for row in legacy_rows:
        has_content = bool(row["extracted_text"] or row["first_500_words"])
        status = "failed" if row["error"] else ("parsed" if has_content else "pending")
        bind.execute(
            sa.text(
                "UPDATE pdf_documents SET status = :status, last_checked_at = :checked_at "
                "WHERE id = :id"
            ),
            {"id": row["id"], "status": status, "checked_at": row["fetched_at"]},
        )
        if row["source_page_id"] is not None:
            bind.execute(
                sa.text(
                    "INSERT INTO pdf_document_sources "
                    "(id, pdf_document_id, source_page_id, anchor_text, first_seen_at, "
                    "last_seen_at, created_at, updated_at) "
                    "VALUES (:id, :pdf_document_id, :source_page_id, :anchor_text, :seen_at, "
                    ":seen_at, :created_at, :updated_at)"
                ),
                {
                    "id": uuid4(),
                    "pdf_document_id": row["id"],
                    "source_page_id": row["source_page_id"],
                    "anchor_text": row["anchor_text"],
                    "seen_at": row["fetched_at"] or now,
                    "created_at": now,
                    "updated_at": now,
                },
            )
        if has_content:
            bind.execute(
                sa.text(
                    "INSERT INTO pdf_content_snapshots "
                    "(id, pdf_document_id, content_hash, text_content, title, file_name, final_url, "
                    "status_code, content_type, content_length, extractor_version, is_complete, "
                    "fetched_at, created_at, updated_at) "
                    "VALUES (:id, :pdf_document_id, :content_hash, :text_content, :title, :file_name, "
                    ":final_url, :status_code, :content_type, :content_length, :extractor_version, "
                    "false, :fetched_at, :created_at, :updated_at)"
                ),
                {
                    "id": uuid4(),
                    "pdf_document_id": row["id"],
                    "content_hash": row["content_hash"],
                    "text_content": row["extracted_text"] or row["first_500_words"],
                    "title": row["title"],
                    "file_name": row["file_name"],
                    "final_url": row["pdf_url"],
                    "status_code": row["status_code"],
                    "content_type": row["content_type"],
                    "content_length": row["content_length"],
                    "extractor_version": "legacy-pypdf",
                    "fetched_at": row["fetched_at"],
                    "created_at": now,
                    "updated_at": now,
                },
            )

    for column_name in (
        "source_page_id",
        "source_page_url",
        "file_name",
        "anchor_text",
        "status_code",
        "content_type",
        "content_length",
        "content_hash",
        "title",
        "extracted_text",
        "first_500_words",
        "fetched_at",
    ):
        op.drop_column("pdf_documents", column_name)


def downgrade() -> None:
    op.add_column("pdf_documents", sa.Column("fetched_at", sa.DateTime(timezone=True)))
    op.add_column("pdf_documents", sa.Column("first_500_words", sa.Text()))
    op.add_column("pdf_documents", sa.Column("extracted_text", sa.Text()))
    op.add_column("pdf_documents", sa.Column("title", sa.Text()))
    op.add_column("pdf_documents", sa.Column("content_hash", sa.String(length=64)))
    op.add_column("pdf_documents", sa.Column("content_length", sa.Integer()))
    op.add_column("pdf_documents", sa.Column("content_type", sa.String(length=255)))
    op.add_column("pdf_documents", sa.Column("status_code", sa.Integer()))
    op.add_column("pdf_documents", sa.Column("anchor_text", sa.Text()))
    op.add_column("pdf_documents", sa.Column("file_name", sa.String(length=512)))
    op.add_column("pdf_documents", sa.Column("source_page_url", sa.Text()))
    op.add_column("pdf_documents", sa.Column("source_page_id", sa.UUID()))
    op.execute(
        """
        UPDATE pdf_documents
        SET extracted_text = snapshots.text_content,
            title = snapshots.title,
            content_hash = snapshots.content_hash,
            content_length = snapshots.content_length,
            content_type = snapshots.content_type,
            status_code = snapshots.status_code,
            file_name = snapshots.file_name,
            fetched_at = snapshots.fetched_at,
            source_page_id = sources.source_page_id,
            anchor_text = sources.anchor_text
        FROM LATERAL (
            SELECT * FROM pdf_content_snapshots snapshots
            WHERE snapshots.pdf_document_id = pdf_documents.id
            ORDER BY snapshots.fetched_at DESC NULLS LAST, snapshots.created_at DESC
            LIMIT 1
        ) snapshots
        LEFT JOIN LATERAL (
            SELECT * FROM pdf_document_sources sources
            WHERE sources.pdf_document_id = pdf_documents.id
            ORDER BY sources.last_seen_at DESC
            LIMIT 1
        ) sources ON true
        """
    )
    op.drop_index("ix_pdf_content_snapshots_pdf_document_id", table_name="pdf_content_snapshots")
    op.drop_table("pdf_content_snapshots")
    op.drop_index("ix_pdf_document_sources_source_page_id", table_name="pdf_document_sources")
    op.drop_index("ix_pdf_document_sources_pdf_document_id", table_name="pdf_document_sources")
    op.drop_table("pdf_document_sources")
    op.drop_column("pdf_documents", "last_checked_at")
    op.drop_column("pdf_documents", "retry_count")
    op.drop_column("pdf_documents", "status")
