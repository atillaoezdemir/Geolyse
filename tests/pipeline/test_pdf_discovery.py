from __future__ import annotations

from urllib.error import URLError

from flows.sitemap.url_discovery_service import UrlDiscoveryService


def test_detects_pdf_links() -> None:
    service = UrlDiscoveryService()
    html = '<a href="https://www.thws.de/docs/module.pdf">Module handbook</a>'

    links = service.discover_pdf_links_from_html(
        source_page_url="https://www.thws.de/studium/",
        html=html,
        check_content_type=False,
    )

    assert len(links) == 1
    assert links[0].pdf_url == "https://www.thws.de/docs/module.pdf"
    assert links[0].anchor_text == "Module handbook"


def test_detects_pdf_links_with_query_string() -> None:
    service = UrlDiscoveryService()
    html = '<a href="/docs/study.pdf?download=1">Download</a>'

    links = service.discover_pdf_links_from_html(
        source_page_url="https://www.thws.de/studium/",
        html=html,
        check_content_type=False,
    )

    assert links[0].pdf_url == "https://www.thws.de/docs/study.pdf?download=1"


def test_resolves_relative_pdf_links() -> None:
    service = UrlDiscoveryService()
    html = '<a href="../docs/form.pdf">Form</a>'

    links = service.discover_pdf_links_from_html(
        source_page_url="https://www.thws.de/studium/bewerbung/",
        html=html,
        check_content_type=False,
    )

    assert links[0].pdf_url == "https://www.thws.de/studium/docs/form.pdf"


def test_deduplicates_pdf_urls() -> None:
    service = UrlDiscoveryService()
    html = """
    <a href="/docs/form.pdf">Form</a>
    <a href="/docs/form.pdf#page=2">Same form</a>
    """

    links = service.discover_pdf_links_from_html(
        source_page_url="https://www.thws.de/studium/",
        html=html,
        check_content_type=False,
    )

    assert [link.pdf_url for link in links] == ["https://www.thws.de/docs/form.pdf"]


def test_detects_pdf_by_content_type(mocker) -> None:
    service = UrlDiscoveryService()
    mocker.patch.object(
        service,
        "_is_pdf_content_type",
        return_value=True,
    )
    html = '<a href="/download/123">Exam regulation</a>'

    links = service.discover_pdf_links_from_html(
        source_page_url="https://www.thws.de/studium/",
        html=html,
    )

    assert links[0].pdf_url == "https://www.thws.de/download/123"


def test_head_timeout_during_pdf_detection_returns_no_links(mocker) -> None:
    service = UrlDiscoveryService()
    mocker.patch.object(
        service,
        "_is_pdf_content_type",
        side_effect=TimeoutError("timed out"),
    )
    html = '<a href="/download/123">Download</a>'

    links = service.discover_pdf_links_from_html(
        source_page_url="https://www.thws.de/studium/",
        html=html,
    )

    assert links == []


def test_failed_head_request_during_pdf_detection_returns_no_links(mocker) -> None:
    service = UrlDiscoveryService()
    mocker.patch.object(
        service,
        "_is_pdf_content_type",
        side_effect=URLError("connection refused"),
    )
    html = '<a href="/download/123">Download</a>'

    links = service.discover_pdf_links_from_html(
        source_page_url="https://www.thws.de/studium/",
        html=html,
    )

    assert links == []


def test_skips_mailto_tel_javascript_and_anchor_links_before_head(mocker) -> None:
    service = UrlDiscoveryService()
    head_check = mocker.patch.object(
        service,
        "_is_pdf_content_type",
        return_value=True,
    )
    html = """
    <a href="mailto:test@example.com">Mail</a>
    <a href="tel:+499311234">Phone</a>
    <a href="javascript:void(0)">JS</a>
    <a href="#section">Section</a>
    """

    links = service.discover_pdf_links_from_html(
        source_page_url="https://www.thws.de/studium/",
        html=html,
    )

    assert links == []
    head_check.assert_not_called()


def test_ignores_pdf_links_outside_allowed_domain() -> None:
    service = UrlDiscoveryService()
    html = '<a href="https://example.com/docs/form.pdf">External form</a>'

    links = service.discover_pdf_links_from_html(
        source_page_url="https://www.thws.de/studium/",
        html=html,
        check_content_type=False,
    )

    assert links == []


def test_respects_max_discovered_urls(mocker) -> None:
    service = UrlDiscoveryService()
    mocker.patch.object(
        service,
        "_fetch_html",
        return_value="""
        <a href="/page-1/">Page 1</a>
        <a href="/page-2/">Page 2</a>
        """,
    )
    head_check = mocker.patch.object(
        service,
        "_is_pdf_content_type",
        return_value=False,
    )

    pages = service.discover_without_sitemap(
        seed_url="https://www.thws.de/",
        max_urls=1,
    )

    assert len(pages) == 1
    head_check.assert_not_called()


def test_does_not_process_already_visited_urls_twice(mocker) -> None:
    service = UrlDiscoveryService()
    fetch_html = mocker.patch.object(
        service,
        "_fetch_html",
        return_value='<a href="/"></a>',
    )

    pages = service.discover_without_sitemap(
        seed_url="https://www.thws.de/",
        max_urls=3,
    )

    assert len(pages) == 1
    assert fetch_html.call_count == 1
