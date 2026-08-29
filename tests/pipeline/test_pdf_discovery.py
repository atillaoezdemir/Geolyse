from __future__ import annotations

from urllib.error import URLError

from flows.sitemap.url_discovery_service import UrlDiscoveryService
from packages.core.crawl_config import ProjectCrawlConfig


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


def test_pdf_link_inherits_source_page_priority() -> None:
    service = UrlDiscoveryService()
    html = '<a href="/docs/module.pdf">Module handbook</a>'

    links = service.discover_pdf_links_from_html(
        source_page_url="https://fiw.thws.de/studienangebot/informatik/",
        html=html,
        check_content_type=False,
    )

    assert links[0].source_priority == 40
    assert links[0].source_priority_reason == "shallow_page"


def test_deduplicates_pdf_urls() -> None:
    service = UrlDiscoveryService(
        scope_config=ProjectCrawlConfig(
            allowed_hosts=("www.thws.de", "fiw.thws.de"),
            respect_robots_txt=False,
        )
    )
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


def test_reuses_pdf_content_type_result_without_dropping_later_source(mocker) -> None:
    service = UrlDiscoveryService(
        scope_config=ProjectCrawlConfig(
            allowed_hosts=("www.thws.de", "fiw.thws.de"),
            respect_robots_txt=False,
        )
    )
    page_html_by_url = {
        "https://www.thws.de/generic/": (
            '<a href="https://www.thws.de/download/123">Exam regulation</a>'
        ),
        "https://fiw.thws.de/studienangebot/": (
            '<a href="https://www.thws.de/download/123">Exam regulation</a>'
        ),
    }
    mocker.patch.object(
        service,
        "_fetch_html",
        side_effect=lambda url, timeout_seconds, retry_count=0: page_html_by_url[url],
    )
    content_type_check = mocker.patch.object(
        service,
        "_is_pdf_content_type",
        return_value=True,
    )

    links_by_page = service.discover_pdf_links_for_pages(
        page_urls=[
            "https://www.thws.de/generic/",
            "https://fiw.thws.de/studienangebot/",
        ],
    )

    assert content_type_check.call_count == 1
    assert links_by_page["https://www.thws.de/generic/"][0].source_priority == 40
    assert links_by_page["https://fiw.thws.de/studienangebot/"][0].source_priority == 40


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


def test_ignores_pdf_links_on_malicious_lookalike_hostname() -> None:
    service = UrlDiscoveryService()
    html = '<a href="https://fiw.thws.de.evil-example.com/docs/form.pdf">External form</a>'

    links = service.discover_pdf_links_from_html(
        source_page_url="https://fiw.thws.de/studienangebot/",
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


def test_internal_discovery_can_skip_pdf_link_discovery(mocker) -> None:
    service = UrlDiscoveryService()
    mocker.patch.object(
        service,
        "_fetch_html",
        return_value='<a href="/docs/handbook.pdf">Handbook</a>',
    )
    discover_pdf_links = mocker.patch.object(service, "_pdf_links")

    pages = service.discover_without_sitemap(
        seed_url="https://www.thws.de/",
        max_urls=1,
        discover_pdf_links=False,
    )

    discover_pdf_links.assert_not_called()
    assert pages[0].pdf_links == ()


def test_internal_discovery_respects_queue_limit_with_multiple_allowed_hosts(mocker) -> None:
    service = UrlDiscoveryService(
        scope_config=ProjectCrawlConfig(
            allowed_hosts=("www.thws.de", "fiw.thws.de"),
            respect_robots_txt=False,
        )
    )
    html_by_url = {
        "https://www.thws.de": """
        <a href="/generic/">Generic</a>
        <a href="https://fiw.thws.de/studienangebot/">Study programs</a>
        """,
        "https://fiw.thws.de/studienangebot/": "",
    }

    def fake_fetch_html(url: str, timeout_seconds: int, retry_count: int = 0) -> str:
        return html_by_url.get(url, "")

    fetch_html = mocker.patch.object(
        service,
        "_fetch_html",
        side_effect=fake_fetch_html,
    )
    mocker.patch.object(
        service,
        "_is_pdf_content_type",
        return_value=False,
    )

    pages = service.discover_without_sitemap(
        seed_url="https://www.thws.de/",
        max_urls=2,
    )

    assert [page.url for page in pages] == [
        "https://www.thws.de",
        "https://www.thws.de/generic/",
    ]
    assert fetch_html.call_args_list[1].kwargs["url"] == "https://www.thws.de/generic/"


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


def test_internal_discovery_respects_max_depth(mocker) -> None:
    service = UrlDiscoveryService(
        scope_config=ProjectCrawlConfig(
            allowed_hosts=("www.uni-bamberg.de",),
            max_depth=1,
            respect_robots_txt=False,
        )
    )
    html_by_url = {
        "https://www.uni-bamberg.de": '<a href="/level-1/">Level 1</a>',
        "https://www.uni-bamberg.de/level-1/": '<a href="/level-1/level-2/">Level 2</a>',
    }
    fetch_html = mocker.patch.object(
        service,
        "_fetch_html",
        side_effect=lambda url, **_: html_by_url.get(url, ""),
    )

    pages = service.discover_without_sitemap(
        seed_url="https://www.uni-bamberg.de",
        max_urls=10,
    )

    assert [page.url for page in pages] == [
        "https://www.uni-bamberg.de",
        "https://www.uni-bamberg.de/level-1/",
    ]
    assert fetch_html.call_count == 2


def test_robots_denial_prevents_html_request(mocker) -> None:
    service = UrlDiscoveryService(
        scope_config=ProjectCrawlConfig(
            allowed_hosts=("www.hs-coburg.de",),
            respect_robots_txt=True,
        )
    )
    mocker.patch.object(service, "_can_fetch_by_robots", return_value=False)
    fetch_html = mocker.patch.object(service, "_fetch_html")

    pages = service.discover_without_sitemap(
        seed_url="https://www.hs-coburg.de",
        max_urls=5,
    )

    assert pages == []
    fetch_html.assert_not_called()


def test_html_fetch_retries_after_timeout(mocker) -> None:
    service = UrlDiscoveryService()
    response = mocker.MagicMock()
    response.geturl.return_value = "https://www.th-nuernberg.de/"
    response.headers.get.side_effect = lambda key, default=None: (
        "text/html; charset=utf-8" if key == "Content-Type" else default
    )
    response.headers.get_content_charset.return_value = "utf-8"
    response.read.return_value = b"<html>ok</html>"
    response.__enter__.return_value = response
    urlopen = mocker.patch(
        "flows.sitemap.url_discovery_service.urlopen",
        side_effect=[TimeoutError("slow"), response],
    )

    html = service._fetch_html(
        "https://www.th-nuernberg.de/",
        timeout_seconds=7,
        retry_count=1,
    )

    assert html == "<html>ok</html>"
    assert urlopen.call_count == 2


def test_html_redirect_outside_scope_is_rejected(mocker) -> None:
    service = UrlDiscoveryService(
        scope_config=ProjectCrawlConfig(
            allowed_hosts=("www.uni-bamberg.de",),
            respect_robots_txt=False,
        )
    )
    response = mocker.MagicMock()
    response.geturl.return_value = "https://external.example/page"
    response.__enter__.return_value = response
    mocker.patch("flows.sitemap.url_discovery_service.urlopen", return_value=response)

    assert (
        service._fetch_html(
            "https://www.uni-bamberg.de/redirect",
            timeout_seconds=10,
        )
        is None
    )


def test_pdf_discovery_stops_at_global_project_limit(mocker) -> None:
    service = UrlDiscoveryService(
        scope_config=ProjectCrawlConfig(
            allowed_hosts=("www.uni-bamberg.de",),
            max_pdfs=1,
            max_pdfs_per_page=3,
            respect_robots_txt=False,
        )
    )
    fetch_html = mocker.patch.object(
        service,
        "_fetch_html",
        side_effect=[
            '<a href="/docs/one.pdf">One</a>',
            '<a href="/docs/two.pdf">Two</a>',
        ],
    )

    links_by_page = service.discover_pdf_links_for_pages(
        [
            "https://www.uni-bamberg.de/studium/one/",
            "https://www.uni-bamberg.de/studium/two/",
        ]
    )

    assert list(links_by_page) == ["https://www.uni-bamberg.de/studium/one/"]
    assert fetch_html.call_count == 1
