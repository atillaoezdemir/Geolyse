from __future__ import annotations

from typing import Sequence

from packages.core.db.models.PageSignal import PageSignalStatus

from ..context import ProjectAuditContext
from ..page_document import PageDocument
from ..signals import SignalDraft


SIGNAL_KEY = "language.hreflang"


class HreflangReciprocityDetector:
    """Checks that hreflang alternates exist and point back at this page.

    A one-way hreflang link is ignored by search and generative engines: the relation only
    counts when both pages declare each other, so each declared alternate is reported
    separately and the page as a whole is reported when it declares none at all.
    """

    name = "hreflang_reciprocity"
    version = "1.0.0"

    def detect(
        self,
        document: PageDocument,
        context: ProjectAuditContext,
    ) -> Sequence[SignalDraft]:
        links = [link for link in document.hreflang_links if link.language != "x-default"]
        if not links:
            return [
                SignalDraft(
                    signal_key=SIGNAL_KEY,
                    status=PageSignalStatus.MISSING,
                    source="html",
                    details={
                        "reason": "no_hreflang_alternates",
                        "relation_count": 0,
                        "reciprocal_count": 0,
                    },
                )
            ]

        drafts: list[SignalDraft] = []
        for link in links:
            known_target = context.find(link.href) is not None
            reciprocal = context.links_back_to(source_url=document.url, target_url=link.href)
            if reciprocal:
                status = PageSignalStatus.VALID
                reason = None
            elif known_target:
                status = PageSignalStatus.MISSING
                reason = "target_does_not_link_back"
            else:
                # The alternate points outside the crawled scope, so reciprocity is unknown
                # rather than broken.
                status = PageSignalStatus.NOT_APPLICABLE
                reason = "target_outside_crawl_scope"

            drafts.append(
                SignalDraft(
                    signal_key=SIGNAL_KEY,
                    status=status,
                    instance_key=link.hreflang,
                    source="html",
                    evidence_type="html_element",
                    evidence_path='link[rel="alternate"][hreflang]',
                    evidence_excerpt=link.href,
                    details={
                        "hreflang": link.hreflang,
                        "target_url": link.href,
                        "target_in_scope": known_target,
                        **({"reason": reason} if reason else {}),
                    },
                )
            )
        return drafts
