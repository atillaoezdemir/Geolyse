from __future__ import annotations

from dataclasses import dataclass

from flows.sitemap.pdf_document_service import (
    FailedPdfFetch,
    PdfDocumentService,
    normalize_text,
)


PDF_OCR_EXTRACTOR_VERSION = "pdf-inspector-ocr-v1"


@dataclass(frozen=True)
class OcrProcessedPdf:
    markdown_content: str
    text_content: str
    processed_pages: list[int]
    pages: list["OcrProcessedPage"]


@dataclass(frozen=True)
class OcrProcessedPage:
    page_number: int
    source: str
    markdown_content: str
    confidence: float | None


class PdfOcrService:
    """Selective local OCR backed by pdf-inspector; it does not call an LLM."""

    def __init__(self, pdf_service: PdfDocumentService | None = None) -> None:
        self.pdf_service = pdf_service or PdfDocumentService()

    def process(self, pdf_url: str, expected_content_hash: str) -> OcrProcessedPdf | FailedPdfFetch:
        downloaded = self.pdf_service.download_bytes_for_ocr(pdf_url)
        if isinstance(downloaded, FailedPdfFetch):
            return downloaded
        if downloaded.content_hash != expected_content_hash:
            return FailedPdfFetch(
                pdf_url=pdf_url,
                status_code=None,
                content_type=None,
                content_length=len(downloaded.pdf_bytes),
                file_name=None,
                error="PDF changed after native extraction; it must be parsed again before OCR.",
                fetched_at=downloaded.fetched_at,
            )

        try:
            import pdf_inspector

            result = pdf_inspector.process_pdf_with_ocr_bytes(
                downloaded.pdf_bytes,
                mode="auto",
            )
        except Exception as exc:
            return FailedPdfFetch(
                pdf_url=pdf_url,
                status_code=None,
                content_type=None,
                content_length=len(downloaded.pdf_bytes),
                file_name=None,
                error=f"PDF OCR failed: {exc}",
                fetched_at=downloaded.fetched_at,
            )

        processed_pages = sorted(
            page.page_number
            for page in result.pages
            if getattr(page.provenance, "source", None) in {"ocr", "fused"}
        )
        pages = [
            OcrProcessedPage(
                page_number=page.page_number,
                source=str(getattr(page.provenance, "source", "native")),
                markdown_content=_normalize_ocr_markdown(page.markdown),
                confidence=getattr(page.provenance, "ocr_confidence", None),
            )
            for page in result.pages
        ]
        markdown_content = _normalize_ocr_markdown(result.markdown)
        if not markdown_content:
            return FailedPdfFetch(
                pdf_url=pdf_url,
                status_code=None,
                content_type=None,
                content_length=len(downloaded.pdf_bytes),
                file_name=None,
                error="PDF OCR completed without Markdown output.",
                fetched_at=downloaded.fetched_at,
            )
        return OcrProcessedPdf(
            markdown_content=markdown_content,
            text_content=normalize_text(markdown_content),
            processed_pages=processed_pages,
            pages=pages,
        )


def _normalize_ocr_markdown(markdown: str) -> str:
    """Apply safe, deterministic whitespace cleanup without changing document structure."""
    lines = [line.rstrip() for line in markdown.replace("\r\n", "\n").split("\n")]
    cleaned: list[str] = []
    previous_blank = False
    for line in lines:
        is_blank = not line.strip()
        if is_blank and previous_blank:
            continue
        cleaned.append(line)
        previous_blank = is_blank
    return "\n".join(cleaned).strip()
