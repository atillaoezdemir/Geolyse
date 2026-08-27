from __future__ import annotations

from typing import Sequence

from packages.core.db.models.PageSignal import PageSignalStatus

from ..context import ProjectAuditContext
from ..language import detect_language
from ..page_document import PageDocument
from ..signals import SignalDraft


SIGNAL_KEY = "language.metadata"


class LanguageMetadataDetector:
    """Checks that the page declares its language and that the declaration matches the text.

    Generative engines use `html@lang` to decide which language a passage belongs to, so a
    missing or wrong declaration makes the page harder to attribute to a language.
    """

    name = "language_metadata"
    version = "1.0.0"

    def detect(
        self,
        document: PageDocument,
        context: ProjectAuditContext,
    ) -> Sequence[SignalDraft]:
        guess = detect_language(document.text)
        declared = document.declared_language
        details: dict[str, object] = {
            "declared_language": declared,
            "detected_language": guess.language,
            "detection_confidence": guess.confidence,
        }

        if not declared:
            return [
                SignalDraft(
                    signal_key=SIGNAL_KEY,
                    status=PageSignalStatus.MISSING,
                    source="html",
                    details={**details, "reason": "lang_attribute_missing"},
                )
            ]

        declared_language = declared.split("-")[0].lower()
        mismatch = guess.language is not None and guess.language != declared_language
        return [
            SignalDraft(
                signal_key=SIGNAL_KEY,
                status=PageSignalStatus.MISSING if mismatch else PageSignalStatus.VALID,
                confidence=guess.confidence if guess.language else 1.0,
                source="html",
                evidence_type="html_attribute",
                evidence_path="html@lang",
                evidence_excerpt=declared,
                details={
                    **details,
                    **({"reason": "declared_language_mismatch"} if mismatch else {}),
                },
            )
        ]
