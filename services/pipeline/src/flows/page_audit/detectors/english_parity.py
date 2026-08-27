from __future__ import annotations

from typing import Sequence
from urllib.parse import urlsplit, urlunsplit

from packages.core.db.models.PageSignal import PageSignalStatus

from ..context import ProjectAuditContext
from ..page_document import PageDocument, normalize_url
from ..signals import SignalDraft


SIGNAL_KEY = "language.en_parity"

ENGLISH_PATH_PREFIXES = ("/en", "/english")


class EnglishParityDetector:
    """Checks whether a non-English page has an English counterpart.

    International audiences ask AI assistants in English, so a German-only page cannot be
    retrieved for those questions. The counterpart is accepted either from an hreflang
    declaration or from an English page found in the crawled scope.
    """

    name = "english_parity"
    version = "1.0.0"

    def detect(
        self,
        document: PageDocument,
        context: ProjectAuditContext,
    ) -> Sequence[SignalDraft]:
        declared = (document.declared_language or "").split("-")[0].lower()
        if declared == "en":
            return [
                SignalDraft(
                    signal_key=SIGNAL_KEY,
                    status=PageSignalStatus.NOT_APPLICABLE,
                    source="html",
                    details={"reason": "page_is_english", "declared_language": declared},
                )
            ]

        declared_alternate = next(
            (link for link in document.hreflang_links if link.language == "en"),
            None,
        )
        if declared_alternate is not None:
            return [
                SignalDraft(
                    signal_key=SIGNAL_KEY,
                    status=PageSignalStatus.VALID,
                    source="html",
                    evidence_type="html_element",
                    evidence_path='link[rel="alternate"][hreflang="en"]',
                    evidence_excerpt=declared_alternate.href,
                    details={
                        "declared_language": declared or None,
                        "counterpart_url": declared_alternate.href,
                        "counterpart_source": "hreflang",
                    },
                )
            ]

        counterpart = _find_english_counterpart(document, context)
        if counterpart is not None:
            return [
                SignalDraft(
                    signal_key=SIGNAL_KEY,
                    status=PageSignalStatus.VALID,
                    confidence=0.5,
                    source="crawl",
                    evidence_type="url",
                    evidence_excerpt=counterpart,
                    details={
                        "declared_language": declared or None,
                        "counterpart_url": counterpart,
                        "counterpart_source": "url_pattern",
                        "reason": "counterpart_found_but_not_declared",
                    },
                )
            ]

        return [
            SignalDraft(
                signal_key=SIGNAL_KEY,
                status=PageSignalStatus.MISSING,
                source="crawl",
                details={
                    "declared_language": declared or None,
                    "reason": "english_counterpart_missing",
                },
            )
        ]


def _find_english_counterpart(
    document: PageDocument,
    context: ProjectAuditContext,
) -> str | None:
    """Look for the same path under an English prefix, e.g. /studium -> /en/studium."""
    parts = urlsplit(document.url)
    if not parts.netloc:
        return None
    path = parts.path or "/"
    if any(path.lower().startswith(prefix) for prefix in ENGLISH_PATH_PREFIXES):
        return None

    for prefix in ENGLISH_PATH_PREFIXES:
        candidate = urlunsplit((parts.scheme, parts.netloc, f"{prefix}{path}", "", ""))
        normalized = normalize_url(candidate)
        if normalized is None:
            continue
        summary = context.pages.get(normalized)
        if summary is None:
            continue
        declared = (summary.declared_language or "en").split("-")[0].lower()
        if declared == "en":
            return candidate
    return None
