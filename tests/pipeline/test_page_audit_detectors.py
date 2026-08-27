from __future__ import annotations

from flows.page_audit.context import ProjectAuditContext
from flows.page_audit.detectors import (
    EnglishParityDetector,
    HreflangReciprocityDetector,
    LanguageMetadataDetector,
    StructuredDataDetector,
)
from flows.page_audit.language import detect_language
from flows.page_audit.page_document import PageDocument
from packages.core.db.models.PageSignal import PageSignalStatus


GERMAN_TEXT = (
    "Der Studiengang vermittelt die Grundlagen der Informatik und wird mit einem Bachelor "
    "abgeschlossen. Die Bewerbung ist online möglich und die Fristen sind auf dieser Seite "
    "zu finden."
)

ENGLISH_TEXT = (
    "The program covers the foundations of computer science and is completed with a bachelor "
    "degree. You can apply online and the deadlines are listed on this page for all applicants."
)


def _document(url: str, body: str, *, lang: str | None = "de", head: str = "") -> PageDocument:
    lang_attribute = f' lang="{lang}"' if lang else ""
    html = f"<html{lang_attribute}><head>{head}</head><body><p>{body}</p></body></html>"
    return PageDocument.from_html(url=url, html=html)


def _signal(drafts, signal_key):
    return next(draft for draft in drafts if draft.signal_key == signal_key)


def test_detect_language_separates_german_and_english() -> None:
    assert detect_language(GERMAN_TEXT).language == "de"
    assert detect_language(ENGLISH_TEXT).language == "en"


def test_detect_language_reports_no_language_for_a_short_sample() -> None:
    guess = detect_language("Informatik")

    assert guess.language is None
    assert guess.confidence == 0.0


def test_language_metadata_is_valid_when_declaration_matches_text() -> None:
    document = _document("https://example.org/studium", GERMAN_TEXT)

    drafts = LanguageMetadataDetector().detect(document, ProjectAuditContext(pages={}))

    assert drafts[0].status is PageSignalStatus.VALID
    assert drafts[0].details["detected_language"] == "de"


def test_language_metadata_is_missing_without_a_lang_attribute() -> None:
    document = _document("https://example.org/studium", GERMAN_TEXT, lang=None)

    drafts = LanguageMetadataDetector().detect(document, ProjectAuditContext(pages={}))

    assert drafts[0].status is PageSignalStatus.MISSING
    assert drafts[0].details["reason"] == "lang_attribute_missing"


def test_language_metadata_is_missing_when_the_declaration_contradicts_the_text() -> None:
    document = _document("https://example.org/programme", ENGLISH_TEXT, lang="de")

    drafts = LanguageMetadataDetector().detect(document, ProjectAuditContext(pages={}))

    assert drafts[0].status is PageSignalStatus.MISSING
    assert drafts[0].details["reason"] == "declared_language_mismatch"


def test_hreflang_is_missing_when_no_alternates_are_declared() -> None:
    document = _document("https://example.org/studium", GERMAN_TEXT)

    drafts = HreflangReciprocityDetector().detect(document, ProjectAuditContext(pages={}))

    assert drafts[0].status is PageSignalStatus.MISSING
    assert drafts[0].details["reason"] == "no_hreflang_alternates"


def test_hreflang_is_valid_only_when_the_alternate_links_back() -> None:
    german = _document(
        "https://example.org/studium",
        GERMAN_TEXT,
        head='<link rel="alternate" hreflang="en" href="https://example.org/en/studium">',
    )
    english = _document(
        "https://example.org/en/studium",
        ENGLISH_TEXT,
        lang="en",
        head='<link rel="alternate" hreflang="de" href="https://example.org/studium">',
    )
    context = ProjectAuditContext.from_documents([german, english])

    drafts = HreflangReciprocityDetector().detect(german, context)

    assert drafts[0].status is PageSignalStatus.VALID
    assert drafts[0].instance_key == "en"


def test_hreflang_is_missing_when_the_alternate_does_not_link_back() -> None:
    german = _document(
        "https://example.org/studium",
        GERMAN_TEXT,
        head='<link rel="alternate" hreflang="en" href="https://example.org/en/studium">',
    )
    english = _document("https://example.org/en/studium", ENGLISH_TEXT, lang="en")
    context = ProjectAuditContext.from_documents([german, english])

    drafts = HreflangReciprocityDetector().detect(german, context)

    assert drafts[0].status is PageSignalStatus.MISSING
    assert drafts[0].details["reason"] == "target_does_not_link_back"


def test_hreflang_target_outside_the_crawl_is_not_counted_as_a_defect() -> None:
    german = _document(
        "https://example.org/studium",
        GERMAN_TEXT,
        head='<link rel="alternate" hreflang="en" href="https://partner.example/en/studium">',
    )
    context = ProjectAuditContext.from_documents([german])

    drafts = HreflangReciprocityDetector().detect(german, context)

    assert drafts[0].status is PageSignalStatus.NOT_APPLICABLE


def test_english_parity_accepts_a_declared_alternate() -> None:
    german = _document(
        "https://example.org/studium",
        GERMAN_TEXT,
        head='<link rel="alternate" hreflang="en" href="https://example.org/en/studium">',
    )

    drafts = EnglishParityDetector().detect(german, ProjectAuditContext(pages={}))

    assert drafts[0].status is PageSignalStatus.VALID
    assert drafts[0].details["counterpart_source"] == "hreflang"


def test_english_parity_finds_an_undeclared_counterpart_in_the_crawl() -> None:
    german = _document("https://example.org/studium", GERMAN_TEXT)
    english = _document("https://example.org/en/studium", ENGLISH_TEXT, lang="en")
    context = ProjectAuditContext.from_documents([german, english])

    drafts = EnglishParityDetector().detect(german, context)

    assert drafts[0].status is PageSignalStatus.VALID
    assert drafts[0].details["reason"] == "counterpart_found_but_not_declared"


def test_english_parity_is_missing_without_any_counterpart() -> None:
    german = _document("https://example.org/studium", GERMAN_TEXT)
    context = ProjectAuditContext.from_documents([german])

    drafts = EnglishParityDetector().detect(german, context)

    assert drafts[0].status is PageSignalStatus.MISSING
    assert drafts[0].details["reason"] == "english_counterpart_missing"


def test_english_parity_does_not_apply_to_english_pages() -> None:
    english = _document("https://example.org/en/studium", ENGLISH_TEXT, lang="en")

    drafts = EnglishParityDetector().detect(english, ProjectAuditContext(pages={}))

    assert drafts[0].status is PageSignalStatus.NOT_APPLICABLE


def test_structured_data_reports_every_check_as_missing_on_a_plain_page() -> None:
    document = _document("https://example.org/studium", GERMAN_TEXT)

    drafts = StructuredDataDetector().detect(document, ProjectAuditContext(pages={}))

    assert {draft.signal_key for draft in drafts} == {
        "structured_data.formats",
        "structured_data.json_ld_parse",
        "schema.course",
        "schema.faq_page",
        "schema.educational_occupational_program",
    }
    assert all(draft.status is PageSignalStatus.MISSING for draft in drafts)


def test_structured_data_recognises_a_declared_course() -> None:
    head = (
        '<script type="application/ld+json">'
        '{"@context": "https://schema.org", "@type": "Course", "name": "Informatik"}'
        "</script>"
    )
    document = _document("https://example.org/studium", GERMAN_TEXT, head=head)

    drafts = StructuredDataDetector().detect(document, ProjectAuditContext(pages={}))

    assert _signal(drafts, "schema.course").status is PageSignalStatus.VALID
    assert _signal(drafts, "structured_data.json_ld_parse").status is PageSignalStatus.VALID
    assert _signal(drafts, "structured_data.formats").details["formats"] == ["json_ld"]
    assert _signal(drafts, "schema.faq_page").status is PageSignalStatus.MISSING


def test_structured_data_reports_invalid_json_ld() -> None:
    head = '<script type="application/ld+json">{"@type": "Course",}</script>'
    document = _document("https://example.org/studium", GERMAN_TEXT, head=head)

    drafts = StructuredDataDetector().detect(document, ProjectAuditContext(pages={}))

    parse_signal = _signal(drafts, "structured_data.json_ld_parse")
    assert parse_signal.status is PageSignalStatus.MISSING
    assert parse_signal.details["reason"] == "json_ld_invalid"
    assert _signal(drafts, "structured_data.formats").status is PageSignalStatus.VALID
