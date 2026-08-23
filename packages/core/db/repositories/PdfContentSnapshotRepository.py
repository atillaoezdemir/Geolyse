from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.repositories.BaseRepository import BaseRepository


class PdfContentSnapshotRepository(BaseRepository[PdfContentSnapshot]):
    @staticmethod
    def find_latest_by_pdf_document_id(
        session: Session,
        pdf_document_id: UUID,
    ) -> PdfContentSnapshot | None:
        return session.scalar(
            select(PdfContentSnapshot)
            .where(PdfContentSnapshot.pdf_document_id == pdf_document_id)
            .order_by(
                PdfContentSnapshot.fetched_at.desc().nullslast(),
                PdfContentSnapshot.created_at.desc(),
            )
            .limit(1)
        )

    @staticmethod
    def create_if_changed(
        session: Session,
        *,
        pdf_document_id: UUID,
        content_hash: str,
        markdown_content: str | None,
        text_content: str | None,
        title: str | None,
        file_name: str | None,
        pdf_type: str | None,
        page_count: int | None,
        confidence: float | None,
        pages_needing_ocr: list[int],
        pages_ocr_processed: list[int],
        pages_with_tables: list[int],
        pages_with_columns: list[int],
        is_complex_layout: bool,
        has_encoding_issues: bool,
        final_url: str,
        status_code: int | None,
        content_type: str | None,
        content_length: int,
        fetched_at: datetime,
        extractor_version: str,
    ) -> tuple[PdfContentSnapshot, bool]:
        existing = session.scalar(
            select(PdfContentSnapshot)
            .where(PdfContentSnapshot.pdf_document_id == pdf_document_id)
            .where(PdfContentSnapshot.content_hash == content_hash)
            .where(PdfContentSnapshot.extractor_version == extractor_version)
            .limit(1)
        )
        if existing is not None:
            return existing, False

        snapshot = PdfContentSnapshot(
            id=uuid4(),
            pdf_document_id=pdf_document_id,
            content_hash=content_hash,
            markdown_content=markdown_content.strip() if markdown_content else None,
            text_content=text_content.strip() if text_content else None,
            title=title.strip() if title else None,
            file_name=file_name,
            pdf_type=pdf_type,
            page_count=page_count,
            confidence=confidence,
            pages_needing_ocr=pages_needing_ocr,
            pages_ocr_processed=pages_ocr_processed,
            pages_with_tables=pages_with_tables,
            pages_with_columns=pages_with_columns,
            is_complex_layout=is_complex_layout,
            has_encoding_issues=has_encoding_issues,
            final_url=final_url,
            status_code=status_code,
            content_type=content_type,
            content_length=content_length,
            extractor_version=extractor_version,
            is_complete=not pages_needing_ocr,
            fetched_at=fetched_at,
        )
        session.add(snapshot)
        return snapshot, True
