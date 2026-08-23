from __future__ import annotations

import re
from dataclasses import dataclass

from flows.sitemap.pdf_document_service import normalize_text
from packages.core.db.repositories.PdfContentSnapshotPageRepository import PdfSnapshotPageInput


PDF_MARKDOWN_NORMALIZER_VERSION = "normalize-v1"


@dataclass(frozen=True)
class NormalizedPdfMarkdown:
    markdown_content: str
    text_content: str
    pages: list[PdfSnapshotPageInput]


class PdfMarkdownNormalizer:
    """Safe formatting repairs only; this component never calls an LLM."""

    def normalize(
        self,
        pages: list[PdfSnapshotPageInput],
    ) -> NormalizedPdfMarkdown:
        normalized_pages = [self._normalize_page(page) for page in pages]
        markdown_content = "\n\n".join(
            _page_marker(page) + "\n\n" + (page.normalized_markdown or "")
            for page in normalized_pages
        ).strip()
        return NormalizedPdfMarkdown(
            markdown_content=markdown_content,
            text_content=normalize_text(markdown_content),
            pages=normalized_pages,
        )

    def _normalize_page(self, page: PdfSnapshotPageInput) -> PdfSnapshotPageInput:
        raw = (page.raw_markdown or "").replace("\r\n", "\n").replace("\r", "\n")
        lines = [line.rstrip() for line in raw.split("\n")]
        cleaned: list[str] = []
        previous_blank = False
        for line in lines:
            line = _split_adjacent_sections(line)
            is_blank = not line.strip()
            if is_blank and previous_blank:
                continue
            cleaned.append(line)
            previous_blank = is_blank
        markdown = "\n".join(cleaned).strip()
        warnings = list(page.normalization_warnings)
        if page.has_table:
            warnings.append("table_layout_preserved")
        if page.has_columns:
            warnings.append("column_layout_preserved")
        if not markdown:
            warnings.append("empty_page_content")
        return PdfSnapshotPageInput(
            page_number=page.page_number,
            source=page.source,
            raw_markdown=page.raw_markdown,
            normalized_markdown=markdown or None,
            text_content=normalize_text(markdown) or None,
            ocr_confidence=page.ocr_confidence,
            has_table=page.has_table,
            has_columns=page.has_columns,
            normalization_warnings=sorted(set(warnings)),
        )


def _split_adjacent_sections(value: str) -> str:
    return re.sub(r"(?<!§)(§\s*\d+)(?=§\s*\d+)", r"\1\n", value)


def _page_marker(page: PdfSnapshotPageInput) -> str:
    layout = []
    if page.has_table:
        layout.append("table")
    if page.has_columns:
        layout.append("column")
    suffix = f" | layout: {','.join(layout)}" if layout else ""
    return f"<!-- page: {page.page_number} | source: {page.source}{suffix} -->"
