from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from packages.core.db.models.PageSignal import PageSignalStatus

from ..context import ProjectAuditContext
from ..page_document import PageDocument
from ..signals import SignalDraft


RULES_VERSION = "schema-rules-v1"

PARSE_SIGNAL_KEY = "structured_data.json_ld_parse"
FORMATS_SIGNAL_KEY = "structured_data.formats"


@dataclass(frozen=True)
class SchemaTypeRule:
    signal_key: str
    technical_name: str
    display_name: str


SCHEMA_TYPE_RULES = (
    SchemaTypeRule(
        signal_key="schema.course",
        technical_name="Course",
        display_name="Course schema",
    ),
    SchemaTypeRule(
        signal_key="schema.faq_page",
        technical_name="FAQPage",
        display_name="FAQ schema",
    ),
    SchemaTypeRule(
        signal_key="schema.educational_occupational_program",
        technical_name="EducationalOccupationalProgram",
        display_name="Study program schema",
    ),
)


class StructuredDataDetector:
    """Checks machine-readable markup: is there any, does it parse, and which types are used.

    Structured data is how a page states plainly what it is about. Without it a generative
    engine has to infer the page type from prose, which it often gets wrong.
    """

    name = "structured_data"
    version = "1.0.0"

    def detect(
        self,
        document: PageDocument,
        context: ProjectAuditContext,
    ) -> Sequence[SignalDraft]:
        drafts = [
            self._formats_signal(document),
            self._parse_signal(document),
        ]
        drafts.extend(self._schema_type_signal(document, rule) for rule in SCHEMA_TYPE_RULES)
        return drafts

    def _formats_signal(self, document: PageDocument) -> SignalDraft:
        formats = document.structured_data_formats
        return SignalDraft(
            signal_key=FORMATS_SIGNAL_KEY,
            status=PageSignalStatus.VALID if formats else PageSignalStatus.MISSING,
            source="html",
            evidence_type="markup" if formats else None,
            evidence_excerpt=", ".join(formats) or None,
            details={"formats": formats, "rules_version": RULES_VERSION},
        )

    def _parse_signal(self, document: PageDocument) -> SignalDraft:
        details = {
            "script_count": document.json_ld_script_count,
            "parse_errors": document.json_ld_parse_errors,
            "rules_version": RULES_VERSION,
        }
        if not document.json_ld_script_count:
            return SignalDraft(
                signal_key=PARSE_SIGNAL_KEY,
                status=PageSignalStatus.MISSING,
                source="json_ld",
                details={**details, "reason": "no_json_ld_block"},
            )
        if document.json_ld_parse_errors:
            return SignalDraft(
                signal_key=PARSE_SIGNAL_KEY,
                status=PageSignalStatus.MISSING,
                source="json_ld",
                evidence_type="parse_error",
                evidence_excerpt=document.json_ld_parse_errors[0][:500],
                details={**details, "reason": "json_ld_invalid"},
            )
        return SignalDraft(
            signal_key=PARSE_SIGNAL_KEY,
            status=PageSignalStatus.VALID,
            source="json_ld",
            evidence_type="markup",
            evidence_path='script[type="application/ld+json"]',
            evidence_excerpt=", ".join(document.json_ld_types)[:500] or None,
            details={**details, "types": document.json_ld_types},
        )

    def _schema_type_signal(self, document: PageDocument, rule: SchemaTypeRule) -> SignalDraft:
        present = document.has_json_ld_type(rule.technical_name)
        return SignalDraft(
            signal_key=rule.signal_key,
            status=PageSignalStatus.VALID if present else PageSignalStatus.MISSING,
            source="json_ld",
            evidence_type="markup" if present else None,
            evidence_path='script[type="application/ld+json"]' if present else None,
            evidence_excerpt=rule.technical_name if present else None,
            details={
                "technical_name": rule.technical_name,
                "display_name": rule.display_name,
                "rules_version": RULES_VERSION,
            },
        )
