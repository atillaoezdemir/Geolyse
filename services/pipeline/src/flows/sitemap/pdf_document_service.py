from __future__ import annotations

import hashlib
import socket
from dataclasses import dataclass
from datetime import datetime, timezone
from email.message import Message
from pathlib import PurePosixPath
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlparse, urlsplit, urlunsplit
from urllib.request import Request, urlopen


DEFAULT_MAX_PDF_BYTES = 20 * 1024 * 1024
PDF_EXTRACTOR_VERSION = "pdf-inspector-native-v1"


@dataclass(frozen=True)
class ParsedPdfDocument:
    pdf_url: str
    final_url: str
    file_name: str
    status_code: int | None
    content_type: str | None
    content_length: int
    content_hash: str
    title: str | None
    markdown_content: str | None
    text_content: str | None
    pdf_type: str | None
    page_count: int | None
    confidence: float | None
    pages_needing_ocr: list[int]
    pages_with_tables: list[int]
    pages_with_columns: list[int]
    is_complex_layout: bool
    has_encoding_issues: bool
    pages: list["ExtractedPdfPage"]
    fetched_at: datetime


@dataclass(frozen=True)
class ExtractedPdfPage:
    page_number: int
    markdown_content: str | None
    needs_ocr: bool


@dataclass(frozen=True)
class FailedPdfFetch:
    pdf_url: str
    status_code: int | None
    content_type: str | None
    content_length: int | None
    file_name: str | None
    error: str
    fetched_at: datetime


PdfFetchResult = ParsedPdfDocument | FailedPdfFetch


@dataclass(frozen=True)
class DownloadedPdfBytes:
    pdf_url: str
    pdf_bytes: bytes
    content_hash: str
    fetched_at: datetime


PdfBytesFetchResult = DownloadedPdfBytes | FailedPdfFetch


def encode_url_for_request(url: str) -> str:
    parts = urlsplit(url)
    encoded_netloc = parts.netloc.encode("idna").decode("ascii")
    encoded_path = quote(parts.path, safe="/%")
    encoded_query = quote(parts.query, safe="=&?/:;+,%")
    return urlunsplit((parts.scheme, encoded_netloc, encoded_path, encoded_query, parts.fragment))


class PdfDocumentService:
    def __init__(
        self,
        max_pdf_bytes: int = DEFAULT_MAX_PDF_BYTES,
        timeout_seconds: int = 20,
        retry_count: int = 2,
        allowed_hosts: tuple[str, ...] | None = None,
        user_agent: str = "GeolyseBot/0.1",
    ) -> None:
        self.max_pdf_bytes = max_pdf_bytes
        self.timeout_seconds = timeout_seconds
        self.retry_count = retry_count
        self.allowed_hosts = {host.lower() for host in allowed_hosts or ()}
        self.user_agent = user_agent

    def fetch_and_parse(self, pdf_url: str) -> PdfFetchResult:
        fetched_at = datetime.now(timezone.utc)
        try:
            request_url = encode_url_for_request(pdf_url)
        except (UnicodeError, ValueError) as exc:
            return _failed_result(pdf_url, None, None, None, None, f"PDF URL encoding failed: {exc}", fetched_at)

        request = Request(request_url, headers={"User-Agent": self.user_agent})
        try:
            status_code, headers, pdf_bytes, final_url = self._download_pdf(request)
            content_type = headers.get("Content-Type")
            content_length = _parse_content_length(headers.get("Content-Length"))
            file_name = derive_pdf_file_name(
                pdf_url=pdf_url,
                content_disposition=headers.get("Content-Disposition"),
            )

            if content_length is not None and content_length > self.max_pdf_bytes:
                return FailedPdfFetch(
                    pdf_url=pdf_url,
                    status_code=status_code,
                    content_type=content_type,
                    content_length=content_length,
                    file_name=file_name,
                    error=f"PDF exceeds size limit of {self.max_pdf_bytes} bytes.",
                    fetched_at=fetched_at,
                )
            if not _is_pdf_content_type(content_type):
                return _failed_result(
                    pdf_url,
                    status_code,
                    content_type,
                    content_length,
                    file_name,
                    f"Expected PDF content but received {content_type or 'no content type'}.",
                    fetched_at,
                )
        except HTTPError as exc:
            return _failed_result(
                pdf_url,
                exc.code,
                exc.headers.get("Content-Type") if exc.headers else None,
                _parse_content_length(exc.headers.get("Content-Length") if exc.headers else None),
                derive_pdf_file_name(
                    pdf_url=pdf_url,
                    content_disposition=exc.headers.get("Content-Disposition") if exc.headers else None,
                ),
                str(exc),
                fetched_at,
            )
        except (URLError, TimeoutError, socket.timeout, OSError) as exc:
            return _failed_result(
                pdf_url,
                None,
                None,
                None,
                derive_pdf_file_name(pdf_url=pdf_url, content_disposition=None),
                str(exc),
                fetched_at,
            )

        actual_content_length = len(pdf_bytes)
        if actual_content_length > self.max_pdf_bytes:
            return _failed_result(
                pdf_url,
                status_code,
                content_type,
                actual_content_length,
                file_name,
                f"PDF exceeds size limit of {self.max_pdf_bytes} bytes.",
                fetched_at,
            )

        content_hash = hashlib.sha256(pdf_bytes).hexdigest()
        file_name = derive_pdf_file_name(
            pdf_url=pdf_url,
            content_disposition=None,
            content_hash=content_hash,
            preferred_file_name=file_name,
        )
        try:
            extracted = _extract_with_pdf_inspector(pdf_bytes)
            extracted_pages = _extract_pages_with_pdf_inspector(pdf_bytes)
        except Exception as exc:
            return _failed_result(
                pdf_url,
                status_code,
                content_type,
                actual_content_length,
                file_name,
                f"PDF parsing failed: {exc}",
                fetched_at,
            )

        return ParsedPdfDocument(
            pdf_url=pdf_url,
            final_url=final_url,
            file_name=file_name,
            status_code=status_code,
            content_type=content_type,
            content_length=actual_content_length,
            content_hash=content_hash,
            title=_as_clean_text(getattr(extracted, "title", None)),
            markdown_content=_as_markdown(getattr(extracted, "markdown", None)),
            text_content=_markdown_to_text(getattr(extracted, "markdown", None)),
            pdf_type=_as_clean_text(getattr(extracted, "pdf_type", None)),
            page_count=_as_int(getattr(extracted, "page_count", None)),
            confidence=_as_float(getattr(extracted, "confidence", None)),
            pages_needing_ocr=_as_page_list(getattr(extracted, "pages_needing_ocr", [])),
            pages_with_tables=_as_page_list(getattr(extracted, "pages_with_tables", [])),
            pages_with_columns=_as_page_list(getattr(extracted, "pages_with_columns", [])),
            is_complex_layout=bool(getattr(extracted, "is_complex_layout", False)),
            has_encoding_issues=bool(getattr(extracted, "has_encoding_issues", False)),
            pages=extracted_pages,
            fetched_at=fetched_at,
        )

    def download_bytes_for_ocr(self, pdf_url: str) -> PdfBytesFetchResult:
        """Download a bounded PDF only for an OCR worker; callers never persist the bytes."""
        fetched_at = datetime.now(timezone.utc)
        try:
            request_url = encode_url_for_request(pdf_url)
        except (UnicodeError, ValueError) as exc:
            return _failed_result(pdf_url, None, None, None, None, f"PDF URL encoding failed: {exc}", fetched_at)

        request = Request(request_url, headers={"User-Agent": self.user_agent})
        try:
            with urlopen(request, timeout=self.timeout_seconds) as response:
                content_type = response.headers.get("Content-Type")
                content_length = _parse_content_length(response.headers.get("Content-Length"))
                if not _is_pdf_content_type(content_type):
                    return _failed_result(
                        pdf_url,
                        response.status,
                        content_type,
                        content_length,
                        None,
                        f"Expected PDF content but received {content_type or 'no content type'}.",
                        fetched_at,
                    )
                if content_length is not None and content_length > self.max_pdf_bytes:
                    return _failed_result(
                        pdf_url,
                        response.status,
                        content_type,
                        content_length,
                        None,
                        f"PDF exceeds size limit of {self.max_pdf_bytes} bytes.",
                        fetched_at,
                    )
                pdf_bytes = response.read(self.max_pdf_bytes + 1)
        except HTTPError as exc:
            return _failed_result(
                pdf_url,
                exc.code,
                exc.headers.get("Content-Type") if exc.headers else None,
                _parse_content_length(exc.headers.get("Content-Length") if exc.headers else None),
                None,
                str(exc),
                fetched_at,
            )
        except (URLError, TimeoutError, socket.timeout, OSError) as exc:
            return _failed_result(pdf_url, None, None, None, None, str(exc), fetched_at)

        if len(pdf_bytes) > self.max_pdf_bytes:
            return _failed_result(
                pdf_url,
                200,
                "application/pdf",
                len(pdf_bytes),
                None,
                f"PDF exceeds size limit of {self.max_pdf_bytes} bytes.",
                fetched_at,
            )
        return DownloadedPdfBytes(
            pdf_url=pdf_url,
            pdf_bytes=pdf_bytes,
            content_hash=hashlib.sha256(pdf_bytes).hexdigest(),
            fetched_at=fetched_at,
        )

    def _download_pdf(self, request: Request) -> tuple[int, Message, bytes, str]:
        last_error: Exception | None = None
        for _attempt in range(self.retry_count + 1):
            try:
                with urlopen(request, timeout=self.timeout_seconds) as response:
                    response_url = response.geturl()
                    final_url = response_url if isinstance(response_url, str) else request.full_url
                    final_host = (urlparse(final_url).hostname or "").lower()
                    if self.allowed_hosts and final_host not in self.allowed_hosts:
                        raise URLError("PDF redirect left the configured crawl scope")
                    return (
                        response.status,
                        response.headers,
                        response.read(self.max_pdf_bytes + 1),
                        final_url,
                    )
            except (URLError, TimeoutError, socket.timeout, OSError) as exc:
                last_error = exc
        if last_error is not None:
            raise last_error
        raise RuntimeError("PDF download failed without an error")


def _extract_with_pdf_inspector(pdf_bytes: bytes) -> Any:
    import pdf_inspector

    return pdf_inspector.process_pdf_bytes(pdf_bytes)


def _extract_pages_with_pdf_inspector(pdf_bytes: bytes) -> list[ExtractedPdfPage]:
    import pdf_inspector

    result = pdf_inspector.extract_pages_markdown_bytes(pdf_bytes)
    return [
        ExtractedPdfPage(
            page_number=page.page + 1,
            markdown_content=_as_markdown(page.markdown),
            needs_ocr=bool(page.needs_ocr),
        )
        for page in result.pages
    ]


def _failed_result(
    pdf_url: str,
    status_code: int | None,
    content_type: str | None,
    content_length: int | None,
    file_name: str | None,
    error: str,
    fetched_at: datetime,
) -> FailedPdfFetch:
    return FailedPdfFetch(
        pdf_url=pdf_url,
        status_code=status_code,
        content_type=content_type,
        content_length=content_length,
        file_name=file_name,
        error=error,
        fetched_at=fetched_at,
    )


def derive_pdf_file_name(
    pdf_url: str,
    content_disposition: str | None,
    content_hash: str | None = None,
    preferred_file_name: str | None = None,
) -> str:
    if preferred_file_name:
        return preferred_file_name
    disposition_file_name = _file_name_from_content_disposition(content_disposition)
    if disposition_file_name:
        return disposition_file_name
    url_file_name = _file_name_from_url(pdf_url)
    if url_file_name:
        return url_file_name
    return f"{content_hash[:16]}.pdf" if content_hash else "document.pdf"


def normalize_text(text: str) -> str:
    return " ".join(text.split())


def _markdown_to_text(markdown: object) -> str | None:
    if not isinstance(markdown, str):
        return None
    return normalize_text(markdown) or None


def _as_clean_text(value: object) -> str | None:
    return normalize_text(value) or None if isinstance(value, str) else None


def _as_markdown(value: object) -> str | None:
    if not isinstance(value, str):
        return None
    return value.strip() or None


def _as_int(value: object) -> int | None:
    return value if isinstance(value, int) else None


def _as_float(value: object) -> float | None:
    return float(value) if isinstance(value, (int, float)) else None


def _as_page_list(value: object) -> list[int]:
    return [page for page in value if isinstance(page, int)] if isinstance(value, list) else []


def _is_pdf_content_type(content_type: str | None) -> bool:
    return bool(content_type and "application/pdf" in content_type.lower())


def _file_name_from_content_disposition(content_disposition: str | None) -> str | None:
    if not content_disposition:
        return None
    message = Message()
    message["content-disposition"] = content_disposition
    filename = message.get_param("filename*", header="content-disposition")
    if isinstance(filename, tuple) and len(filename) == 3:
        _, _, encoded_filename = filename
        return _clean_file_name(unquote(encoded_filename))
    if isinstance(filename, str):
        encoded_value = filename.split("''", 1)[-1] if "''" in filename else filename
        return _clean_file_name(unquote(encoded_value.strip('"')))
    plain_filename = message.get_filename()
    return _clean_file_name(unquote(plain_filename)) if plain_filename else None


def _file_name_from_url(pdf_url: str) -> str | None:
    file_name = PurePosixPath(urlsplit(pdf_url).path).name
    return _clean_file_name(unquote(file_name)) if file_name else None


def _clean_file_name(file_name: str) -> str | None:
    cleaned = " ".join(file_name.replace("/", " ").replace("\\", " ").split())
    return cleaned or None


def _parse_content_length(value: str | None) -> int | None:
    try:
        return int(value) if value is not None else None
    except ValueError:
        return None
