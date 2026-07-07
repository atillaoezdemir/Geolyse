from __future__ import annotations

from urllib.error import URLError

from flows.sitemap.pdf_document_service import (
    FailedPdfFetch,
    PdfDocumentService,
    derive_pdf_file_name,
    encode_url_for_request,
    first_words,
)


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


def test_extracts_first_500_words_from_pdf_text() -> None:
    text = " ".join(f"word{i}" for i in range(510))

    result = first_words(text, limit=500)

    assert len(result.split()) == 500
    assert result.split()[0] == "word0"
    assert result.split()[-1] == "word499"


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
