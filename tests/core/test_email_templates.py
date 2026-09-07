from __future__ import annotations

from datetime import UTC, datetime

from packages.core.email_templates import (
    CompletionEmailContext,
    CompletionEmailMetric,
    render_pipeline_completion_email,
)


def test_completion_email_renders_german_subject_html_and_text() -> None:
    message = render_pipeline_completion_email(
        CompletionEmailContext(
            recipient="anna@example.com",
            project_name="TH Nürnberg - Fakultät Informatik",
            domain="www.th-nuernberg.de",
            started_at=datetime(2026, 9, 7, 20, 15, 4, tzinfo=UTC),
            completed_at=datetime(2026, 9, 7, 20, 22, 9, tzinfo=UTC),
            metrics=(
                CompletionEmailMetric("Webseiten analysiert", 246),
                CompletionEmailMetric("PDF-Dokumente verarbeitet", 18),
            ),
            completed_stage_count=7,
        )
    )

    assert message.subject == "GEOlyse-Analyse abgeschlossen - TH Nürnberg - Fakultät Informatik"
    assert message.body
    assert message.html_body is not None
    assert "Ihre GEOlyse-Analyse ist abgeschlossen" in message.body
    assert "Erfolgreich abgeschlossen" in message.body
    assert "TH Nürnberg - Fakultät Informatik" in message.body
    assert "07.09.2026, 20:22 Uhr UTC" in message.body
    assert "2026-09-07T20:22:09" not in message.body
    assert "Webseiten analysiert" in message.html_body
    assert "PDF-Dokumente verarbeitet" in message.html_body
    assert "Viele Grüße" in message.html_body


def test_completion_email_omits_optional_values_when_missing() -> None:
    message = render_pipeline_completion_email(
        CompletionEmailContext(
            recipient="anna@example.com",
            project_name="Minimalprojekt",
            domain=None,
            started_at=None,
            completed_at=None,
        )
    )

    assert "Domain:" not in message.body
    assert "Dauer:" not in message.body
    assert "Analyse auf einen Blick" not in message.body
    assert "Verarbeitung" not in message.body
    assert message.html_body is not None
    assert "Analyse auf einen Blick" not in message.html_body
    assert "Minimalprojekt" in message.html_body


def test_completion_email_escapes_html_special_characters() -> None:
    message = render_pipeline_completion_email(
        CompletionEmailContext(
            recipient="anna@example.com",
            project_name='Projekt <KI> & "SEO"',
            domain="example.edu/?a=1&b=2",
            started_at=None,
            completed_at=datetime(2026, 9, 7, 20, 22, tzinfo=UTC),
        )
    )

    assert message.html_body is not None
    assert "Projekt &lt;KI&gt; &amp; &quot;SEO&quot;" in message.html_body
    assert "example.edu/?a=1&amp;b=2" in message.html_body
    assert "<KI>" not in message.html_body
