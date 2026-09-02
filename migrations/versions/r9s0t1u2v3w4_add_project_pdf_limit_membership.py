"""add project PDF limit membership

Revision ID: r9s0t1u2v3w4
Revises: q8r9s0t1u2v3
Create Date: 2026-09-01 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "r9s0t1u2v3w4"
down_revision: Union[str, Sequence[str], None] = "q8r9s0t1u2v3"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "pdf_documents",
        sa.Column("is_within_project_limit", sa.Boolean(), nullable=False, server_default=sa.true()),
    )
    op.create_index(
        "ix_pdf_documents_project_limit_membership",
        "pdf_documents",
        ["project_id", "is_within_project_limit"],
    )
    # Existing projects may already have more documents than their configured cap.
    # Retain the earliest discovered documents as the stable active set; the rest remain
    # available as historical records but cannot enter any pipeline stage.
    op.execute(
        sa.text(
            """
            WITH ranked_documents AS (
                SELECT pdf.id,
                       row_number() OVER (
                           PARTITION BY pdf.project_id
                           ORDER BY pdf.created_at ASC, pdf.id ASC
                       ) AS rank,
                       project.max_pdfs
                FROM pdf_documents AS pdf
                JOIN projects AS project ON project.id = pdf.project_id
            )
            UPDATE pdf_documents AS pdf
            SET is_within_project_limit = (ranked_documents.rank <= ranked_documents.max_pdfs)
            FROM ranked_documents
            WHERE pdf.id = ranked_documents.id
            """
        )
    )
    op.alter_column("pdf_documents", "is_within_project_limit", server_default=None)


def downgrade() -> None:
    op.drop_index("ix_pdf_documents_project_limit_membership", table_name="pdf_documents")
    op.drop_column("pdf_documents", "is_within_project_limit")
