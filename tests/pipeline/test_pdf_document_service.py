from __future__ import annotations

from types import SimpleNamespace
from urllib.error import URLError

from flows.sitemap.pdf_document_service import (
    ExtractedPdfPage,
    FailedPdfFetch,
    ParsedPdfDocument,
    PdfDocumentService,
    derive_pdf_file_name,
    encode_url_for_request,
)


def test_parses_pdf_bytes_to_full_markdown_with_pdf_inspector(mocker) -> None:
    response = mocker.MagicMock()
    response.status = 200
    response.headers = {"Content-Type": "application/pdf", "Content-Length": "4"}
    response.read.return_value = b"%PDF"
    response.geturl.return_value = "https://www.thws.de/documents/form.pdf"
    response.__enter__.return_value = response
    mocker.patch("flows.sitemap.pdf_document_service.urlopen", return_value=response)
    mocker.patch(
        "flows.sitemap.pdf_document_service._extract_with_pdf_inspector",
        return_value=SimpleNamespace(
            title="Form",
            markdown="# Form\n\nAll document content",
            pdf_type="text_based",
            page_count=2,
            confidence=0.98,
            pages_needing_ocr=[],
            pages_with_tables=[1],
            pages_with_columns=[],
            is_complex_layout=True,
            has_encoding_issues=False,
        ),
    )
    mocker.patch(
        "flows.sitemap.pdf_document_service._extract_pages_with_pdf_inspector",
        return_value=[ExtractedPdfPage(page_number=1, markdown_content="# Form", needs_ocr=False)],
    )

    result = PdfDocumentService().fetch_and_parse("https://www.thws.de/documents/form.pdf")

    assert isinstance(result, ParsedPdfDocument)
    assert result.markdown_content == "# Form\n\nAll document content"
    assert result.text_content == "# Form All document content"
    assert result.pages_with_tables == [1]


def test_extracts_file_name_from_url_with_umlaut() -> None:
    file_name = derive_pdf_file_name(
        pdf_url="https://www.thws.de/docs/Pr%C3%BCfungsordnung.pdf?download=1",
        content_disposition=None,
    )

    assert file_name == "Prüfungsordnung.pdf"


def test_extracts_file_name_from_content_disposition() -> None:
    file_name = derive_pdf_file_name(
        pdf_url="https://www.thws.de/download",
        content_disposition="attachment; filename*=UTF-8''Modulhandbuch%20Informatik.pdf",
    )

    assert file_name == "Modulhandbuch Informatik.pdf"


def test_failed_pdf_fetch_returns_failure_without_raising(mocker) -> None:
    mocker.patch(
        "flows.sitemap.pdf_document_service.urlopen",
        side_effect=URLError("network down"),
    )
    service = PdfDocumentService()

    result = service.fetch_and_parse("https://www.thws.de/documents/form.pdf")

    assert isinstance(result, FailedPdfFetch)
    assert result.pdf_url == "https://www.thws.de/documents/form.pdf"
    assert "network down" in result.error


def test_encode_url_for_request_encodes_o_umlaut() -> None:
    encoded_url = encode_url_for_request("https://www.thws.de/docs/Prüfungsordnung.pdf")

    assert encoded_url == "https://www.thws.de/docs/Pr%C3%BCfungsordnung.pdf"


def test_encode_url_for_request_encodes_a_umlaut() -> None:
    encoded_url = encode_url_for_request("https://www.thws.de/docs/Anträge.pdf")

    assert encoded_url == "https://www.thws.de/docs/Antr%C3%A4ge.pdf"


def test_encode_url_for_request_encodes_u_umlaut() -> None:
    encoded_url = encode_url_for_request("https://www.thws.de/docs/Übersicht.pdf")

    assert encoded_url == "https://www.thws.de/docs/%C3%9Cbersicht.pdf"


def test_encode_url_for_request_encodes_spaces() -> None:
    encoded_url = encode_url_for_request("https://www.thws.de/docs/module handbook.pdf")

    assert encoded_url == "https://www.thws.de/docs/module%20handbook.pdf"


def test_encode_url_for_request_preserves_already_encoded_values() -> None:
    encoded_url = encode_url_for_request("https://www.thws.de/docs/Pr%C3%BCfung.pdf")

    assert encoded_url == "https://www.thws.de/docs/Pr%C3%BCfung.pdf"


def test_failed_url_encoding_returns_failure_without_raising(mocker) -> None:
    mocker.patch(
        "flows.sitemap.pdf_document_service.encode_url_for_request",
        side_effect=ValueError("bad url"),
    )
    service = PdfDocumentService()

    result = service.fetch_and_parse("https://www.thws.de/docs/form.pdf")

    assert isinstance(result, FailedPdfFetch)
    assert "PDF URL encoding failed" in result.error
