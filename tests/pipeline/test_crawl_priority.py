from __future__ import annotations

import pytest

from packages.core.crawl_config import ProjectCrawlConfig
from packages.core.crawl_priority import (
    CrawlPriority,
    calculate_url_priority,
    is_url_host_allowed,
    normalize_url_for_crawl,
)


@pytest.mark.parametrize(
    ("host", "url"),
    [
        ("www.uni-bamberg.de", "https://www.uni-bamberg.de/studium/master/"),
        ("www.th-nuernberg.de", "https://www.th-nuernberg.de/studium/angebote/"),
        ("www.hs-coburg.de", "https://www.hs-coburg.de/studium/bachelor/"),
        ("www.thws.de", "https://www.thws.de/studium/"),
    ],
)
def test_generic_priority_is_identical_across_university_hosts(host: str, url: str) -> None:
    config = ProjectCrawlConfig(
        allowed_hosts=(host,),
        include_path_prefixes=("/studium",),
    )
    result = calculate_url_priority(url, config=config)
    assert result.is_allowed is True
    assert result.priority == CrawlPriority.INCLUDED_PATH
    assert result.reason == "configured_include_path"


def test_multiple_explicit_thws_hosts_are_supported_without_alias_assumptions() -> None:
    config = ProjectCrawlConfig(
        allowed_hosts=("www.thws.de", "fiw.thws.de"),
        include_path_prefixes=("/",),
    )
    assert calculate_url_priority("https://fiw.thws.de/studienangebot/", config).is_allowed
    assert not calculate_url_priority("https://international.thws.de/", config).is_allowed


def test_exclusion_has_precedence_and_uses_path_boundaries() -> None:
    config = ProjectCrawlConfig(
        allowed_hosts=("www.uni-bamberg.de",),
        include_path_prefixes=("/",),
        exclude_path_prefixes=("/admin",),
    )
    assert calculate_url_priority("https://www.uni-bamberg.de/admin/login", config).reason == "path_excluded"
    assert calculate_url_priority("https://www.uni-bamberg.de/administration", config).is_allowed


def test_query_and_fragment_do_not_change_scope_matching() -> None:
    config = ProjectCrawlConfig(
        allowed_hosts=("www.hs-coburg.de",),
        include_path_prefixes=("/studium",),
    )
    result = calculate_url_priority(
        "https://www.hs-coburg.de/studium/?campaign=x#bewerbung", config
    )
    assert result.is_allowed
    assert result.normalized_url == "https://www.hs-coburg.de/studium/"


def test_external_and_lookalike_hosts_are_rejected() -> None:
    config = ProjectCrawlConfig(allowed_hosts=("www.uni-bamberg.de",))
    assert calculate_url_priority("https://example.org/studium", config).reason == "host_not_allowed"
    assert (
        calculate_url_priority("https://www.uni-bamberg.de.evil.example/studium", config).reason
        == "host_not_allowed"
    )


def test_sitemap_document_uses_host_scope_before_path_scope() -> None:
    config = ProjectCrawlConfig(
        allowed_hosts=("www.uni-bamberg.de",),
        include_path_prefixes=("/studium",),
    )
    sitemap_url = "https://www.uni-bamberg.de/sitemap.xml"
    assert is_url_host_allowed(sitemap_url, config)
    assert calculate_url_priority(sitemap_url, config).reason == "path_not_included"


def test_non_default_ports_are_rejected_by_project_scope() -> None:
    config = ProjectCrawlConfig(allowed_hosts=("www.hs-coburg.de",))
    result = calculate_url_priority("https://www.hs-coburg.de:8443/studium", config)
    assert result.reason == "port_not_allowed"
    assert result.is_allowed is False


def test_relative_links_are_resolved_before_normalization() -> None:
    result = normalize_url_for_crawl(
        "../docs/form.pdf#page=2",
        base_url="https://www.uni-bamberg.de/studium/bewerbung/",
        preserve_query=True,
    )
    assert result == "https://www.uni-bamberg.de/studium/docs/form.pdf"


def test_default_ports_are_removed_without_rewriting_http_to_https() -> None:
    assert normalize_url_for_crawl("http://www.thws.de:80/studium/#top") == (
        "http://www.thws.de/studium/"
    )
    assert normalize_url_for_crawl("https://www.thws.de:443/studium/") == (
        "https://www.thws.de/studium/"
    )


def test_empty_and_malformed_urls_are_handled_safely() -> None:
    assert calculate_url_priority("").normalized_url is None
    assert normalize_url_for_crawl("https:///missing-host") is None
    assert normalize_url_for_crawl("https://example.org:invalid/path") is None
