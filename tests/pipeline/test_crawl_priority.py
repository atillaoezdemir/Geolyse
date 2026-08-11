from __future__ import annotations

from packages.core.crawl_priority import (
    CrawlPriority,
    calculate_url_priority,
    normalize_url_for_crawl,
)


def test_fiw_study_programs_urls_receive_highest_priority() -> None:
    result = calculate_url_priority("https://fiw.thws.de/studienangebot/informatik/")

    assert result.priority == CrawlPriority.FIW_STUDY_PROGRAMS
    assert result.reason == "fiw_study_programs"


def test_thws_prospective_students_urls_receive_second_priority() -> None:
    result = calculate_url_priority(
        "https://www.thws.de/studieninteressierte/bewerbung/",
    )

    assert result.priority == CrawlPriority.THWS_PROSPECTIVE_STUDENTS
    assert result.reason == "thws_prospective_students"


def test_other_fiw_urls_are_prioritized_before_generic_www_urls() -> None:
    fiw_result = calculate_url_priority("https://fiw.thws.de/fakultaet/")
    www_result = calculate_url_priority("https://www.thws.de/hochschule/")

    assert fiw_result.priority == CrawlPriority.FIW_GENERAL
    assert www_result.priority == CrawlPriority.THWS_GENERAL
    assert fiw_result.priority < www_result.priority


def test_fragments_do_not_create_distinct_normalized_urls() -> None:
    first_url = normalize_url_for_crawl("https://www.thws.de/studieninteressierte/#apply")
    second_url = normalize_url_for_crawl("https://www.thws.de/studieninteressierte/")

    assert first_url == second_url


def test_relative_links_are_resolved_before_normalization() -> None:
    result = normalize_url_for_crawl(
        "../docs/form.pdf#page=2",
        base_url="https://www.thws.de/studieninteressierte/bewerbung/",
        preserve_query=True,
    )

    assert result == "https://www.thws.de/studieninteressierte/docs/form.pdf"


def test_malicious_lookalike_hostname_is_not_classified_as_thws() -> None:
    result = calculate_url_priority("https://fiw.thws.de.evil-example.com/studienangebot/")

    assert result.priority == CrawlPriority.FALLBACK
    assert result.is_allowed is False


def test_empty_and_malformed_urls_are_handled_safely() -> None:
    empty_result = calculate_url_priority("")
    malformed_result = normalize_url_for_crawl("https:///missing-host")

    assert empty_result.normalized_url is None
    assert empty_result.priority == CrawlPriority.FALLBACK
    assert malformed_result is None


def test_http_thws_urls_are_canonicalized_to_https() -> None:
    result = normalize_url_for_crawl("http://www.thws.de/studieninteressierte/#top")

    assert result == "https://www.thws.de/studieninteressierte/"
