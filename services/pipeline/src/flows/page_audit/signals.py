from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from typing import Any

from packages.core.db.models.PageSignal import PageSignalStatus


AUDIT_VERSION = "page-audit-v1"

DEFAULT_INSTANCE_KEY = "default"


@dataclass(frozen=True)
class SignalDraft:
    """A detector finding before it is attached to an audit run."""

    signal_key: str
    status: PageSignalStatus
    confidence: float = 1.0
    instance_key: str = DEFAULT_INSTANCE_KEY
    source: str | None = None
    evidence_type: str | None = None
    evidence_path: str | None = None
    evidence_excerpt: str | None = None
    details: dict[str, Any] = field(default_factory=dict)


def signal_fingerprint(draft: SignalDraft) -> str:
    """Content identity of a finding, so two runs of a page can be compared cheaply."""
    payload = json.dumps(
        {
            "signal_key": draft.signal_key,
            "instance_key": draft.instance_key,
            "status": draft.status.value,
            "evidence_path": draft.evidence_path,
            "evidence_excerpt": draft.evidence_excerpt,
            "details": draft.details,
        },
        sort_keys=True,
        default=str,
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()
