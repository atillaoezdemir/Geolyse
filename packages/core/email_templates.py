from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from html import escape

from packages.core.email import EmailMessage


@dataclass(frozen=True)
class CompletionEmailMetric:
    label: str
    value: int


@dataclass(frozen=True)
class CompletionEmailContext:
    recipient: str
    project_name: str
    domain: str | None
    started_at: datetime | None
    completed_at: datetime | None
    metrics: tuple[CompletionEmailMetric, ...] = ()
    completed_stage_count: int | None = None


def render_pipeline_completion_email(context: CompletionEmailContext) -> EmailMessage:
    subject = f"GEOlyse-Analyse abgeschlossen - {context.project_name}"
    return EmailMessage(
        recipient=context.recipient,
        subject=subject,
        body=_render_completion_text(context),
        html_body=_render_completion_html(context),
    )


def _render_completion_text(context: CompletionEmailContext) -> str:
    lines = [
        "GEOlyse",
        "",
        "ANALYSE ABGESCHLOSSEN",
        "",
        "Ihre GEOlyse-Analyse ist abgeschlossen",
        "",
        (
            f'Die Analyse für "{context.project_name}" wurde erfolgreich abgeschlossen. '
            "Die Ergebnisse, Bewertungen und daraus abgeleiteten Aufgaben stehen nun in "
            "GEOlyse zur Verfügung."
        ),
        "",
        "Zusammenfassung",
        f"Projekt: {context.project_name}",
    ]
    if context.domain:
        lines.append(f"Domain: {context.domain}")
    lines.append("Status: Erfolgreich abgeschlossen")
    if context.started_at is not None:
        lines.append(f"Gestartet: {_format_datetime_de(context.started_at)}")
    if context.completed_at is not None:
        lines.append(f"Abgeschlossen: {_format_datetime_de(context.completed_at)}")
    duration = _format_duration(context.started_at, context.completed_at)
    if duration is not None:
        lines.append(f"Dauer: {duration}")
    if context.metrics:
        lines.extend(["", "Analyse auf einen Blick"])
        lines.extend(f"{metric.value}: {metric.label}" for metric in context.metrics)
    if context.completed_stage_count:
        lines.extend(
            [
                "",
                "Verarbeitung",
                f"{context.completed_stage_count} Analyseschritte wurden erfolgreich "
                "abgeschlossen.",
            ]
        )
    lines.extend(
        [
            "",
            "Viele Grüße",
            "Ihr GEOlyse-Team",
            "",
            "Diese Nachricht wurde automatisch von GEOlyse erstellt.",
        ]
    )
    return "\n".join(lines)


def _render_completion_html(context: CompletionEmailContext) -> str:
    rows = [
        _summary_row("Projekt", context.project_name),
        _summary_row("Status", "Erfolgreich abgeschlossen", accent=True),
    ]
    if context.domain:
        rows.insert(1, _summary_row("Domain", context.domain))
    if context.started_at is not None:
        rows.append(_summary_row("Gestartet", _format_datetime_de(context.started_at)))
    if context.completed_at is not None:
        rows.append(_summary_row("Abgeschlossen", _format_datetime_de(context.completed_at)))
    duration = _format_duration(context.started_at, context.completed_at)
    if duration is not None:
        rows.append(_summary_row("Dauer", duration))

    metrics_html = ""
    if context.metrics:
        metrics_html = f"""
          <tr>
            <td style="padding:0 36px 8px 36px;">
              <h2 style="margin:0 0 14px 0;color:#17212b;font-size:18px;line-height:24px;font-weight:700;">Analyse auf einen Blick</h2>
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0">
                <tr>{''.join(_metric_cell(metric) for metric in context.metrics)}</tr>
              </table>
            </td>
          </tr>
        """

    processing_html = ""
    if context.completed_stage_count:
        processing_html = f"""
          <tr>
            <td style="padding:0 36px 28px 36px;">
              <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background:#ffffff;border:1px solid #d9e2ea;border-radius:8px;">
                <tr>
                  <td style="padding:18px 20px;">
                    <p style="margin:0 0 6px 0;color:#17212b;font-size:15px;line-height:22px;font-weight:700;">Verarbeitung</p>
                    <p style="margin:0;color:#66778a;font-size:14px;line-height:22px;">{context.completed_stage_count} Analyseschritte wurden erfolgreich abgeschlossen.</p>
                  </td>
                </tr>
              </table>
            </td>
          </tr>
        """

    project_name = escape(context.project_name)
    return f"""<!doctype html>
<html lang="de">
  <head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>{escape(f"GEOlyse-Analyse abgeschlossen - {context.project_name}")}</title>
  </head>
  <body style="margin:0;padding:0;background:#f3f6f9;color:#17212b;font-family:Inter,Segoe UI,Helvetica Neue,Arial,sans-serif;">
    <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background:#f3f6f9;">
      <tr>
        <td align="center" style="padding:32px 16px;">
          <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="max-width:660px;background:#ffffff;border:1px solid #d9e2ea;border-radius:8px;overflow:hidden;">
            <tr>
              <td style="padding:34px 36px 24px 36px;border-top:4px solid #f26422;">
                <p style="margin:0 0 26px 0;color:#17212b;font-size:24px;line-height:28px;font-weight:800;"><span style="color:#f26422;">GEO</span><span style="font-style:italic;">lyse</span></p>
                <p style="margin:0 0 10px 0;color:#f26422;font-size:12px;line-height:18px;font-weight:800;letter-spacing:0.08em;text-transform:uppercase;">Analyse abgeschlossen</p>
                <h1 style="margin:0;color:#17212b;font-size:28px;line-height:36px;font-weight:800;">Ihre GEOlyse-Analyse ist abgeschlossen</h1>
                <p style="margin:16px 0 0 0;color:#66778a;font-size:16px;line-height:25px;">Die Analyse für &bdquo;{project_name}&ldquo; wurde erfolgreich abgeschlossen. Die Ergebnisse, Bewertungen und daraus abgeleiteten Aufgaben stehen nun in GEOlyse zur Verfügung.</p>
              </td>
            </tr>
            <tr>
              <td style="padding:0 36px 28px 36px;">
                <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background:#eef2f6;border:1px solid #d9e2ea;border-radius:8px;">
                  {''.join(rows)}
                </table>
              </td>
            </tr>
            {metrics_html}
            {processing_html}
            <tr>
              <td style="padding:4px 36px 34px 36px;">
                <p style="margin:0 0 4px 0;color:#17212b;font-size:15px;line-height:23px;">Viele Grüße</p>
                <p style="margin:0;color:#17212b;font-size:15px;line-height:23px;font-weight:700;">Ihr GEOlyse-Team</p>
              </td>
            </tr>
            <tr>
              <td style="padding:18px 36px;background:#f8fafc;border-top:1px solid #d9e2ea;">
                <p style="margin:0;color:#66778a;font-size:12px;line-height:18px;">Diese Nachricht wurde automatisch von GEOlyse erstellt.</p>
              </td>
            </tr>
          </table>
        </td>
      </tr>
    </table>
  </body>
</html>"""


def _summary_row(label: str, value: str, *, accent: bool = False) -> str:
    value_color = "#f26422" if accent else "#17212b"
    return f"""
      <tr>
        <td style="padding:14px 18px;border-bottom:1px solid #d9e2ea;color:#66778a;font-size:13px;line-height:20px;width:38%;">{escape(label)}</td>
        <td style="padding:14px 18px;border-bottom:1px solid #d9e2ea;color:{value_color};font-size:14px;line-height:20px;font-weight:700;">{escape(value)}</td>
      </tr>
    """


def _metric_cell(metric: CompletionEmailMetric) -> str:
    return f"""
      <td width="33.333%" valign="top" style="padding:0 8px 16px 0;">
        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background:#eef2f6;border:1px solid #d9e2ea;border-radius:8px;">
          <tr>
            <td style="padding:18px 12px;text-align:center;">
              <p style="margin:0;color:#17212b;font-size:26px;line-height:32px;font-weight:800;">{metric.value}</p>
              <p style="margin:4px 0 0 0;color:#66778a;font-size:12px;line-height:17px;">{escape(metric.label)}</p>
            </td>
          </tr>
        </table>
      </td>
    """


def _format_datetime_de(value: datetime) -> str:
    aware_value = value if value.tzinfo is not None else value.replace(tzinfo=UTC)
    utc_value = aware_value.astimezone(UTC)
    return utc_value.strftime("%d.%m.%Y, %H:%M Uhr UTC")


def _format_duration(started_at: datetime | None, completed_at: datetime | None) -> str | None:
    if started_at is None or completed_at is None:
        return None
    duration_seconds = int((completed_at - started_at).total_seconds())
    if duration_seconds < 0:
        return None
    minutes, seconds = divmod(duration_seconds, 60)
    hours, minutes = divmod(minutes, 60)
    if hours:
        return f"{hours} Std. {minutes} Min."
    if minutes:
        return f"{minutes} Min. {seconds} Sek."
    return f"{seconds} Sek."
