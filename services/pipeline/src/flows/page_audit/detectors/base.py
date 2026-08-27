from __future__ import annotations

from typing import Protocol, Sequence

from ..context import ProjectAuditContext
from ..page_document import PageDocument
from ..signals import SignalDraft


class Detector(Protocol):
    """A rule-based check over one page.

    Detectors are pure: same page and context in, same signals out. They never fetch anything
    and never write to the database, which is what keeps the audit cheap and repeatable.
    """

    name: str
    version: str

    def detect(
        self,
        document: PageDocument,
        context: ProjectAuditContext,
    ) -> Sequence[SignalDraft]: ...
