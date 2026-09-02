from __future__ import annotations

import json
from decimal import Decimal
from types import SimpleNamespace

import pytest

from packages.core.formal_reports import (
    FormalReportGenerationError,
    _generate_narrative,
    _parse_narrative,
    _render_html,
    render_formal_report_pdf,
)


def _snapshot() -> dict[str, object]:
    return {
        "pages": [{"ref": "P-0001"}],
        "pdfs": [{"ref": "D-0001"}],
    }


def test_formal_narrative_accepts_only_known_evidence_references() -> None:
    payload = {
        "executive_summary": "The assessment is evidence-based.",
        "key_findings": [{"title": "Finding", "analysis": "Detail", "source_refs": ["P-0001"]}],
        "opportunities": [],
        "action_plan": [{"priority": "high", "action": "Improve", "rationale": "Evidence", "source_refs": ["D-0001"]}],
        "limitations": ["One source was unavailable."],
    }

    parsed = _parse_narrative(json.dumps(payload), _snapshot())

    assert parsed["executive_summary"] == payload["executive_summary"]


def test_formal_narrative_rejects_unknown_evidence_references() -> None:
    payload = {
        "executive_summary": "The assessment is evidence-based.",
        "key_findings": [{"title": "Finding", "analysis": "Detail", "source_refs": ["P-9999"]}],
        "opportunities": [], "action_plan": [], "limitations": [],
    }

    with pytest.raises(FormalReportGenerationError, match="invalid evidence reference"):
        _parse_narrative(json.dumps(payload), _snapshot())


def test_formal_renderer_returns_a_pdf_with_evidence_links() -> None:
    snapshot = {
        "project": {"name": "Example University", "domain": "example.edu"},
        "analysis": {
            "completed_at": "2026-09-02 12:00 UTC",
            "project_score": 72.5,
            "coverage": {
                "urls_completed": 1,
                "urls_total": 1,
                "pdfs_evaluated": 1,
                "pdfs_total": 1,
                "urls_failed": 0,
                "pdfs_failed": 0,
            },
        },
        "pages": [{"ref": "P-0001", "url": "https://example.edu", "evaluation_status": "completed", "score": 72.5, "summary": "A source."}],
        "pdfs": [{"ref": "D-0001", "url": "https://example.edu/report.pdf", "status": "parsed", "score": 70, "summary": "A PDF source."}],
    }
    narrative = {
        "executive_summary": "The analysis identifies a documented improvement opportunity.",
        "key_findings": [{"title": "Finding", "analysis": "Evidence-based detail.", "source_refs": ["P-0001"]}],
        "opportunities": [],
        "action_plan": [{"priority": "high", "action": "Improve", "rationale": "Evidence supports it.", "source_refs": ["D-0001"]}],
        "limitations": ["The scope reflects the completed analysis."],
    }

    try:
        pdf = render_formal_report_pdf(
            snapshot=snapshot, narrative=narrative, language="de", document_number="GEO-20260902-00000001"
        )
    except OSError as exc:
        pytest.skip(f"WeasyPrint system libraries are provided by the container image: {exc}")

    assert pdf.startswith(b"%PDF")
    assert len(pdf) > 1_000


def test_formal_narrative_retries_schema_failure_and_totals_usage() -> None:
    snapshot = _snapshot() | {
        "project": {"name": "Example", "domain": "example.edu"},
        "analysis": {"coverage": {}},
        "actions": [],
    }
    valid = {
        "executive_summary": "A formal evidence-based assessment.",
        "key_findings": [], "opportunities": [], "action_plan": [], "limitations": [],
    }
    client = _NarrativeClient(["{\"summary\": \"wrong schema\"}", json.dumps(valid)])

    narrative, usage = _generate_narrative(snapshot, "en", client)

    assert narrative == valid
    assert client.calls == 2
    assert usage.input_tokens == 20
    assert usage.output_tokens == 8
    assert usage.thinking_tokens == 4
    assert usage.total_tokens == 32
    assert usage.estimated_cost == Decimal("0.0003")


def test_formal_appendix_uses_short_links_titles_and_recorded_issues() -> None:
    snapshot = {
        "project": {"name": "Example", "domain": "example.edu"},
        "analysis": {
            "completed_at": "2026-09-02 12:00 UTC", "project_score": 70,
            "coverage": {"urls_completed": 1, "urls_total": 1, "pdfs_evaluated": 0, "pdfs_total": 0, "urls_failed": 0, "pdfs_failed": 0},
        },
        "pages": [{"ref": "P-0001", "url": "https://example.edu/a/long/page", "title": "Programme overview", "evaluation_status": "completed", "score": 70, "gaps": ["Missing date."], "recommendations": []}],
        "pdfs": [],
    }
    narrative = {"executive_summary": "Formal summary.", "key_findings": [], "opportunities": [], "action_plan": [], "limitations": []}

    rendered = _render_html(snapshot, narrative, "en", "GEO-1", 1)

    assert "Programme overview" in rendered
    assert ">https://example.edu/a/long/page<" not in rendered
    assert "example.edu/…/long/page" in rendered
    assert "Missing date." in rendered
    assert "<th>Summary</th>" not in rendered


class _NarrativeClient:
    provider: str = "mock"
    model: str = "mock"

    def __init__(self, responses: list[str]) -> None:
        self.responses = responses
        self.calls = 0

    def generate_with_usage(
        self, prompt: str, generation_config: dict[str, object] | None = None
    ) -> SimpleNamespace:
        response = self.responses[self.calls]
        self.calls += 1
        return SimpleNamespace(
            text=response,
            input_tokens=10,
            output_tokens=4,
            thinking_tokens=2,
            total_tokens=16,
            estimated_cost=Decimal("0.00015"),
            cost_currency="USD",
        )
