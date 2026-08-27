from __future__ import annotations

from dataclasses import dataclass

from .page_document import PageDocument, normalize_url


@dataclass(frozen=True)
class PageSummary:
    """The small part of a page other pages need to be audited against."""

    normalized_url: str
    declared_language: str | None
    hreflang_targets: dict[str, str]

    @classmethod
    def from_document(cls, document: PageDocument) -> PageSummary | None:
        if document.normalized_url is None:
            return None
        targets = {
            link.normalized_href: link.hreflang
            for link in document.hreflang_links
            if link.normalized_href
        }
        return cls(
            normalized_url=document.normalized_url,
            declared_language=document.declared_language,
            hreflang_targets=targets,
        )


@dataclass(frozen=True)
class ProjectAuditContext:
    """Project-wide view used by detectors that compare pages with each other."""

    pages: dict[str, PageSummary]

    @classmethod
    def from_documents(cls, documents: list[PageDocument]) -> ProjectAuditContext:
        summaries: dict[str, PageSummary] = {}
        for document in documents:
            summary = PageSummary.from_document(document)
            if summary is not None:
                summaries[summary.normalized_url] = summary
        return cls(pages=summaries)

    def find(self, url: str | None) -> PageSummary | None:
        normalized = normalize_url(url)
        if normalized is None:
            return None
        return self.pages.get(normalized)

    def links_back_to(self, *, source_url: str | None, target_url: str | None) -> bool:
        """Whether the target page declares an hreflang link back to the source page."""
        target = self.find(target_url)
        normalized_source = normalize_url(source_url)
        if target is None or normalized_source is None:
            return False
        return normalized_source in target.hreflang_targets
