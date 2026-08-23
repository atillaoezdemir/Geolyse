from __future__ import annotations

import hashlib
import socket
from dataclasses import dataclass
from datetime import datetime, timezone
from email.message import Message
from io import BytesIO
from pathlib import PurePosixPath
from urllib.error import HTTPError, URLError
from urllib.parse import quote, unquote, urlparse, urlsplit, urlunsplit
from urllib.request import Request, urlopen

from pypdf import PdfReader


DEFAULT_MAX_PDF_BYTES = 20 * 1024 * 1024


@dataclass(frozen=True)
class ParsedPdfDocument:
    pdf_url: str
    file_name: str
    status_code: int | None
    content_type: str | None
    content_length: int
    content_hash: str
    title: str | None
    extracted_text: str
    first_500_words: str
    fetched_at: datetime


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


def encode_url_for_request(
    url: str,
) -> str:
    parts = urlsplit(url)
    encoded_netloc = parts.netloc.encode("idna").decode("ascii")
    encoded_path = quote(parts.path, safe="/%")
    encoded_query = quote(parts.query, safe="=&?/:;+,%")

    return urlunsplit(
        (
            parts.scheme,
            encoded_netloc,
            encoded_path,
            encoded_query,
            parts.fragment,
        )
    )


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

    def fetch_and_parse(
        self,
        pdf_url: str,
    ) -> PdfFetchResult:
        fetched_at = datetime.now(timezone.utc)

        try:
            request_url = encode_url_for_request(pdf_url)
        except (UnicodeError, ValueError) as exc:
            return FailedPdfFetch(
                pdf_url=pdf_url,
                status_code=None,
                content_type=None,
                content_length=None,
                file_name=derive_pdf_file_name(
                    pdf_url=pdf_url,
                    content_disposition=None,
                ),
                error=f"PDF URL encoding failed: {exc}",
                fetched_at=fetched_at,
            )

        request = Request(
            request_url,
            headers={"User-Agent": self.user_agent},
        )

        try:
            status_code, headers, pdf_bytes = self._download_pdf(request)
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

        except HTTPError as exc:
            return FailedPdfFetch(
                pdf_url=pdf_url,
                status_code=exc.code,
                content_type=exc.headers.get("Content-Type") if exc.headers else None,
                content_length=_parse_content_length(
                    exc.headers.get("Content-Length") if exc.headers else None,
                ),
                file_name=derive_pdf_file_name(
                    pdf_url=pdf_url,
                    content_disposition=exc.headers.get("Content-Disposition")
                    if exc.headers
                    else None,
                ),
                error=str(exc),
                fetched_at=fetched_at,
            )
        except (URLError, TimeoutError, socket.timeout, OSError) as exc:
            return FailedPdfFetch(
                pdf_url=pdf_url,
                status_code=None,
                content_type=None,
                content_length=None,
                file_name=derive_pdf_file_name(
                    pdf_url=pdf_url,
                    content_disposition=None,
                ),
                error=str(exc),
                fetched_at=fetched_at,
            )

        actual_content_length = len(pdf_bytes)

        if actual_content_length > self.max_pdf_bytes:
            return FailedPdfFetch(
                pdf_url=pdf_url,
                status_code=status_code,
                content_type=content_type,
                content_length=actual_content_length,
                file_name=file_name,
                error=f"PDF exceeds size limit of {self.max_pdf_bytes} bytes.",
                fetched_at=fetched_at,
            )

        content_hash = hashlib.sha256(pdf_bytes).hexdigest()
        file_name = derive_pdf_file_name(
            pdf_url=pdf_url,
            content_disposition=None,
            content_hash=content_hash,
            preferred_file_name=file_name,
        )

        try:
            extracted_text, title = extract_pdf_text_and_title(pdf_bytes)
        except Exception as exc:
            return FailedPdfFetch(
                pdf_url=pdf_url,
                status_code=status_code,
                content_type=content_type,
                content_length=actual_content_length,
                file_name=file_name,
                error=f"PDF parsing failed: {exc}",
                fetched_at=fetched_at,
            )

        return ParsedPdfDocument(
            pdf_url=pdf_url,
            file_name=file_name,
            status_code=status_code,
            content_type=content_type,
            content_length=actual_content_length,
            content_hash=content_hash,
            title=title,
            extracted_text=extracted_text,
            first_500_words=first_words(extracted_text, limit=500),
            fetched_at=fetched_at,
        )

    def _download_pdf(self, request: Request) -> tuple[int, Message, bytes]:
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
                    )
            except (URLError, TimeoutError, socket.timeout, OSError) as exc:
                last_error = exc
        if last_error is not None:
            raise last_error
        raise RuntimeError("PDF download failed without an error")


def extract_pdf_text_and_title(
    pdf_bytes: bytes,
) -> tuple[str, str | None]:
    reader = PdfReader(BytesIO(pdf_bytes))
    page_texts: list[str] = []

    for page in reader.pages:
        page_text = page.extract_text() or ""
        cleaned_page_text = normalize_text(page_text)

        if cleaned_page_text:
            page_texts.append(cleaned_page_text)

    metadata_title = None

    if reader.metadata is not None and reader.metadata.title:
        metadata_title = normalize_text(str(reader.metadata.title)) or None

    return normalize_text(" ".join(page_texts)), metadata_title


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

    if content_hash:
        return f"{content_hash[:16]}.pdf"

    return "document.pdf"


def first_words(
    text: str,
    limit: int,
) -> str:
    words = normalize_text(text).split()
    return " ".join(words[:limit])


def normalize_text(
    text: str,
) -> str:
    return " ".join(text.split())


def _file_name_from_content_disposition(
    content_disposition: str | None,
) -> str | None:
    if not content_disposition:
        return None

    message = Message()
    message["content-disposition"] = content_disposition

    filename = message.get_param("filename*", header="content-disposition")

    if isinstance(filename, tuple) and len(filename) == 3:
        _, _, encoded_filename = filename
        return _clean_file_name(unquote(encoded_filename))

    if isinstance(filename, str):
        encoded_value = filename

        if "''" in encoded_value:
            encoded_value = encoded_value.split("''", 1)[1]

        return _clean_file_name(unquote(encoded_value.strip('"')))

    plain_filename = message.get_filename()

    if plain_filename:
        return _clean_file_name(unquote(plain_filename))

    return None


def _file_name_from_url(
    pdf_url: str,
) -> str | None:
    parsed_url = urlparse(pdf_url)
    basename = PurePosixPath(parsed_url.path).name

    if not basename:
        return None

    return _clean_file_name(unquote(basename))


def _clean_file_name(
    file_name: str,
) -> str | None:
    cleaned = file_name.replace("\\", "/").rsplit("/", 1)[-1].strip()

    return cleaned or None


def _parse_content_length(
    value: str | None,
) -> int | None:
    if value is None:
        return None

    try:
        return int(value)
    except ValueError:
        return None
