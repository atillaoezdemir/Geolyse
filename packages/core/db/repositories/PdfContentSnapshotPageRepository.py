from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from packages.core.db.models.PdfContentSnapshotPage import PdfContentSnapshotPage


@dataclass(frozen=True)
class PdfSnapshotPageInput:
    page_number: int
    source: str
    raw_markdown: str | None
    normalized_markdown: str | None
    text_content: str | None
    ocr_confidence: float | None
    has_table: bool
    has_columns: bool
    normalization_warnings: list[str]


class PdfContentSnapshotPageRepository:
    @staticmethod
    def find_by_snapshot_id(session: Session, snapshot_id: UUID) -> list[PdfContentSnapshotPage]:
        return list(
            session.scalars(
                select(PdfContentSnapshotPage)
                .where(PdfContentSnapshotPage.pdf_content_snapshot_id == snapshot_id)
                .order_by(PdfContentSnapshotPage.page_number.asc())
            ).all()
        )

    @staticmethod
    def create_many_if_empty(
        session: Session,
        snapshot_id: UUID,
        pages: list[PdfSnapshotPageInput],
    ) -> bool:
        existing = session.scalar(
            select(PdfContentSnapshotPage.id)
            .where(PdfContentSnapshotPage.pdf_content_snapshot_id == snapshot_id)
            .limit(1)
        )
        if existing is not None:
            return False
        session.add_all(
            PdfContentSnapshotPage(
                id=uuid4(),
                pdf_content_snapshot_id=snapshot_id,
                page_number=page.page_number,
                source=page.source,
                raw_markdown=page.raw_markdown,
                normalized_markdown=page.normalized_markdown,
                text_content=page.text_content,
                ocr_confidence=page.ocr_confidence,
                has_table=page.has_table,
                has_columns=page.has_columns,
                normalization_warnings=page.normalization_warnings,
            )
            for page in pages
        )
        # SessionLocal disables autoflush. The normalizer reads these page rows in
        # the same PDF pipeline run, so make them queryable before that step.
        session.flush()
        return True
