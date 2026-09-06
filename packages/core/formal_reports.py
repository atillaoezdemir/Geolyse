from __future__ import annotations

import hashlib
import html
import json
import os
import re
from base64 import b64encode
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from typing import Any, Protocol
from urllib.parse import urlparse
from uuid import UUID

from sqlalchemy import or_, select
from packages.core.db.models.FormalReport import FormalReportStatus
from packages.core.db.models.LLMPageEvaluationRun import LLMPageEvaluationRun
from packages.core.db.models.PageContentEvaluationRun import PageContentEvaluationRun
from packages.core.db.models.PdfDocument import PdfDocument
from packages.core.db.models.PdfContentSnapshot import PdfContentSnapshot
from packages.core.db.models.PdfLlmEvaluationRun import PdfLlmEvaluationRun
from packages.core.db.models.PipelineRun import PipelineRun
from packages.core.db.models.Project import Project
from packages.core.db.models.ProjectContentEvaluationRun import ProjectContentEvaluationRun
from packages.core.db.models.PipelineRunContentEvaluation import PipelineRunContentEvaluation
from packages.core.db.models.RecommendationTask import RecommendationStatus, RecommendationTask
from packages.core.db.models.URL import URL
from packages.core.db.models.URLContentSnapshot import URLContentSnapshot
from packages.core.db.repositories.FormalReportRepository import FormalReportRepository
from packages.core.llm_pipeline.score_contract import SCORE_CONTRACT_VERSION
class FormalReportGenerationError(RuntimeError):
    pass


class NarrativeClient(Protocol):
    @property
    def provider(self) -> str: ...

    @property
    def model(self) -> str: ...

    def generate_with_usage(
        self, prompt: str, generation_config: dict[str, object] | None = None
    ) -> Any: ...


@dataclass(frozen=True)
class NarrativeGenerationUsage:
    input_tokens: int
    output_tokens: int
    thinking_tokens: int
    total_tokens: int
    estimated_cost: Decimal | None
    cost_currency: str | None


def generate_formal_report(report_id: UUID, client: NarrativeClient) -> dict[str, Any]:
    """Generate one immutable artifact. The caller owns its pipeline lifecycle."""
    with _session_report(report_id) as report:
        report.status = FormalReportStatus.GENERATING
        snapshot = report.source_snapshot or _build_source_snapshot(
            report.project_id, report.source_pipeline_run_id
        )
        report.source_snapshot = snapshot
        language = report.language.value
        document_number = report.document_number
        archive_version = report.archive_version

    try:
        narrative, generation = _generate_narrative(snapshot, language, client)
        pdf = render_formal_report_pdf(
            snapshot=snapshot,
            narrative=narrative,
            language=language,
            document_number=document_number,
            archive_version=archive_version,
        )
    except Exception as exc:
        with _session_report(report_id) as failed_report:
            failed_report.status = FormalReportStatus.FAILED
            failed_report.error_message = _safe_error(str(exc))
        raise

    with _session_report(report_id) as completed_report:
        completed_report.status = FormalReportStatus.COMPLETED
        completed_report.narrative = narrative
        completed_report.file_name = _file_name(snapshot, completed_report.document_number, language)
        completed_report.pdf_content = pdf
        completed_report.pdf_sha256 = hashlib.sha256(pdf).hexdigest()
        completed_report.generated_at = datetime.now(timezone.utc)
        completed_report.error_message = None
        completed_report.provider = client.provider
        completed_report.model = client.model
        completed_report.input_tokens = generation.input_tokens
        completed_report.output_tokens = generation.output_tokens
        completed_report.thinking_tokens = generation.thinking_tokens
        completed_report.total_tokens = generation.total_tokens
        completed_report.estimated_cost = generation.estimated_cost
        completed_report.cost_currency = generation.cost_currency

    return {
        "report_id": str(report_id),
        "status": FormalReportStatus.COMPLETED.value,
        "input_tokens": generation.input_tokens,
        "output_tokens": generation.output_tokens,
        "thinking_tokens": generation.thinking_tokens,
        "total_tokens": generation.total_tokens,
        "estimated_cost": str(generation.estimated_cost) if generation.estimated_cost else None,
        "provider": client.provider,
        "model": client.model,
        "cost_currency": generation.cost_currency,
    }


def _build_source_snapshot(project_id: UUID, pipeline_run_id: UUID) -> dict[str, Any]:
    from infra.db.session import get_session

    with get_session() as session:
        project = session.get(Project, project_id)
        source_run = session.get(PipelineRun, pipeline_run_id)
        if project is None or source_run is None:
            raise FormalReportGenerationError("The report source is no longer available")

        urls = list(session.scalars(select(URL).where(URL.project_id == project_id).order_by(URL.url)).all())
        page_evaluations = {
            item.url_id: item
            for item in session.scalars(
                select(PageContentEvaluationRun)
                .where(PageContentEvaluationRun.project_id == project_id)
                .where(PageContentEvaluationRun.pipeline_run_id == pipeline_run_id)
            ).all()
        }
        html_evaluations = {
            item.url_id: item
            for item in session.scalars(
                select(LLMPageEvaluationRun)
                .where(LLMPageEvaluationRun.project_id == project_id)
                .where(LLMPageEvaluationRun.pipeline_run_id == pipeline_run_id)
            ).all()
        }
        latest_page_content = _latest_snapshot_by_parent(
            session.scalars(
                select(URLContentSnapshot)
                .where(URLContentSnapshot.url_id.in_([url.id for url in urls]))
                .order_by(
                    URLContentSnapshot.url_id,
                    URLContentSnapshot.fetched_at.desc().nullslast(),
                    URLContentSnapshot.created_at.desc(),
                )
            ).all(),
            lambda item: item.url_id,
        ) if urls else {}
        page_rows: list[dict[str, Any]] = []
        for index, url in enumerate(urls, start=1):
            aggregate = page_evaluations.get(url.id)
            html_evaluation = html_evaluations.get(url.id)
            evaluation = aggregate or html_evaluation
            content = latest_page_content.get(url.id)
            page_rows.append(
                {
                    "ref": f"P-{index:04d}",
                    "url": url.url,
                    "title": _source_title(content.title if content else None, content.h1 if content else None, url.url),
                    "crawl_status": url.status.value,
                    "score": _number(evaluation.final_score) if evaluation else None,
                    "evaluation_status": evaluation.status if evaluation else "not_evaluated",
                    "summary": _short(evaluation.summary if evaluation else None, 1200),
                    "gaps": _strings(evaluation.gaps if evaluation else []),
                    "recommendations": _strings(evaluation.recommendations if evaluation else []),
                    "error": _short(url.error, 500),
                }
            )

        documents = list(
            session.scalars(
                select(PdfDocument)
                .where(PdfDocument.project_id == project_id)
                .order_by(PdfDocument.pdf_url)
            ).all()
        )
        pdf_evaluations = {
            item.pdf_document_id: item
            for item in session.scalars(
                select(PdfLlmEvaluationRun)
                .where(PdfLlmEvaluationRun.project_id == project_id)
                .where(PdfLlmEvaluationRun.pipeline_run_id == pipeline_run_id)
            ).all()
        }
        latest_pdf_content = _latest_snapshot_by_parent(
            session.scalars(
                select(PdfContentSnapshot)
                .where(PdfContentSnapshot.pdf_document_id.in_([document.id for document in documents]))
                .order_by(
                    PdfContentSnapshot.pdf_document_id,
                    PdfContentSnapshot.fetched_at.desc().nullslast(),
                    PdfContentSnapshot.created_at.desc(),
                )
            ).all(),
            lambda item: item.pdf_document_id,
        ) if documents else {}
        pdf_rows = [
            {
                "ref": f"D-{index:04d}",
                "url": document.pdf_url,
                "title": _source_title(
                    latest_pdf_content[document.id].title if document.id in latest_pdf_content else None,
                    latest_pdf_content[document.id].file_name if document.id in latest_pdf_content else None,
                    document.pdf_url,
                ),
                "status": document.status.value,
                "included_in_analysis": document.is_within_project_limit,
                "score": _number(pdf_evaluations[document.id].final_score)
                if document.id in pdf_evaluations
                else None,
                "evaluation_status": pdf_evaluations[document.id].status
                if document.id in pdf_evaluations
                else "not_evaluated",
                "summary": _short(
                    pdf_evaluations[document.id].executive_summary if document.id in pdf_evaluations else None,
                    1200,
                ),
                "gaps": _strings(pdf_evaluations[document.id].gaps if document.id in pdf_evaluations else []),
                "recommendations": _strings(
                    pdf_evaluations[document.id].recommendations if document.id in pdf_evaluations else []
                ),
                "error": _short(document.error, 500),
            }
            for index, document in enumerate(documents, start=1)
        ]
        action_rows = list(
            session.scalars(
                select(RecommendationTask)
                .where(RecommendationTask.project_id == project_id)
                .where(RecommendationTask.status == RecommendationStatus.OPEN)
                .where(RecommendationTask.is_current.is_(True))
                .order_by(RecommendationTask.priority.desc(), RecommendationTask.created_at.asc())
            ).all()
        )
        url_refs = {str(url.id): row["ref"] for url, row in zip(urls, page_rows, strict=True)}
        actions = [
            {
                "title": _short(action.description, 300) or "Recommendation",
                "reason": _short(action.reason, 600),
                "priority": action.priority.value,
                "source_ref": url_refs.get(str(action.url_id)),
            }
            for action in action_rows
        ]
        project_aggregate = session.scalar(
            select(ProjectContentEvaluationRun)
            .outerjoin(
                PipelineRunContentEvaluation,
                PipelineRunContentEvaluation.evaluation_run_id == ProjectContentEvaluationRun.id,
            )
            .where(ProjectContentEvaluationRun.project_id == project_id)
            .where(
                or_(
                    PipelineRunContentEvaluation.pipeline_run_id == pipeline_run_id,
                    ProjectContentEvaluationRun.pipeline_run_id == pipeline_run_id,
                )
            )
            .order_by(ProjectContentEvaluationRun.created_at.desc())
            .limit(1)
        )
        statuses = Counter(row["crawl_status"] for row in page_rows)
        pdf_statuses = Counter(row["status"] for row in pdf_rows)
        completed_page_scores = [row["score"] for row in page_rows if row["score"] is not None]
        return {
            "schema_version": "formal-report-v1",
            "score_contract_version": SCORE_CONTRACT_VERSION,
            "project": {
                "id": str(project.id),
                "name": project.name,
                "domain": project.domain,
                "website_url": project.website_url,
            },
            "analysis": {
                "pipeline_run_id": str(source_run.id),
                "completed_at": _datetime(source_run.completed_at or source_run.created_at),
                "provider": source_run.provider,
                "model": source_run.model,
                "project_score": _number(project_aggregate.final_score) if project_aggregate else None,
                "project_summary": _short(project_aggregate.summary if project_aggregate else None, 2000),
                "coverage": {
                    "urls_total": len(page_rows),
                    "urls_completed": statuses.get("done", 0),
                    "urls_failed": statuses.get("failed", 0),
                    "pages_scored": len(completed_page_scores),
                    "page_score_average": round(sum(completed_page_scores) / len(completed_page_scores), 1)
                    if completed_page_scores
                    else None,
                    "pdfs_total": len(pdf_rows),
                    "pdfs_failed": pdf_statuses.get("failed", 0),
                    "pdfs_evaluated": sum(1 for row in pdf_rows if row["score"] is not None),
                },
            },
            "pages": page_rows,
            "pdfs": pdf_rows,
            "actions": actions,
        }


def _generate_narrative(
    snapshot: dict[str, Any], language: str, client: NarrativeClient
) -> tuple[dict[str, Any], NarrativeGenerationUsage]:
    prompt = _narrative_prompt(_narrative_input(snapshot), language)
    responses = []
    last_error: FormalReportGenerationError | None = None
    for attempt in range(2):
        response = client.generate_with_usage(
            prompt,
            generation_config={
                "responseMimeType": "application/json",
                "maxOutputTokens": int(os.getenv("FORMAL_REPORT_MAX_OUTPUT_TOKENS", "16000")),
                "thinkingConfig": {
                    "thinkingLevel": os.getenv("FORMAL_REPORT_THINKING_LEVEL", "medium")
                },
            },
        )
        responses.append(response)
        try:
            narrative = _parse_narrative(response.text, snapshot)
        except FormalReportGenerationError as exc:
            last_error = exc
            prompt = (
                f"{prompt}\n\nYour previous response did not comply with the required JSON schema. "
                "Return only one valid JSON object with the exact required keys and source_refs."
            )
            continue
        return narrative, _total_generation_usage(responses)
    raise last_error or FormalReportGenerationError("The narrative model returned an incomplete report")


def _narrative_input(snapshot: dict[str, Any]) -> dict[str, Any]:
    pages = list(snapshot.get("pages", []))
    pdfs = list(snapshot.get("pdfs", []))
    pages.sort(key=lambda row: (row.get("score") is None, row.get("score") or 101, row["ref"]))
    pdfs.sort(key=lambda row: (row.get("score") is None, row.get("score") or 101, row["ref"]))
    candidate = {
        "project": snapshot["project"],
        "analysis": snapshot["analysis"],
        "actions": list(snapshot.get("actions", []))[:150],
        "pages": pages[:500],
        "pdfs": pdfs[:300],
    }
    maximum = int(os.getenv("FORMAL_REPORT_MAX_INPUT_TOKENS", "300000")) * 4
    encoded = json.dumps(candidate, ensure_ascii=False, default=str)
    if len(encoded) <= maximum:
        return candidate
    # Preserve coverage/action facts first; reduce per-source prose deterministically.
    for collection in (candidate["pages"], candidate["pdfs"]):
        for row in collection:
            row["summary"] = _short(row.get("summary"), 240)
            row["gaps"] = list(row.get("gaps", []))[:3]
            row["recommendations"] = list(row.get("recommendations", []))[:3]
    encoded = json.dumps(candidate, ensure_ascii=False, default=str)
    if len(encoded) <= maximum:
        return candidate

    # The complete inventory stays in the immutable snapshot/PDF appendices.
    # Drop lowest-priority narrative source rows until the LLM package is within its hard limit.
    while len(encoded) > maximum and (candidate["pages"] or candidate["pdfs"]):
        if candidate["pdfs"]:
            candidate["pdfs"].pop()
        elif candidate["pages"]:
            candidate["pages"].pop()
        encoded = json.dumps(candidate, ensure_ascii=False, default=str)
    return candidate


def _narrative_prompt(facts: dict[str, Any], language: str) -> str:
    language_name = "German" if language == "de" else "English"
    return (
        "You write a formal, evidence-based institutional website-analysis report. "
        f"Write in {language_name}. Never invent facts, URLs, documents, scores, or references. "
        "No casual language, emoji, markdown, or mention of prompts/LLMs. "
        "Use the exact English JSON keys below even when writing German prose. "
        "Return strict JSON with executive_summary (string), key_findings (array of objects with "
        "title, analysis, source_refs), opportunities (same shape), action_plan (objects with "
        "priority, action, rationale, source_refs), and limitations (array of strings). "
        "Every finding/opportunity/action must have at least one valid P-#### or D-#### source_refs value.\n"
        "Required JSON shape: {\"executive_summary\": \"...\", \"key_findings\": [], "
        "\"opportunities\": [], \"action_plan\": [], \"limitations\": []}.\n"
        f"EVIDENCE FACTS:\n{json.dumps(facts, ensure_ascii=False, default=str)}"
    )


def _parse_narrative(raw: str, snapshot: dict[str, Any]) -> dict[str, Any]:
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())
    try:
        value = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise FormalReportGenerationError("The narrative model returned invalid JSON") from exc
    if isinstance(value, dict) and isinstance(value.get("report"), dict):
        value = value["report"]
    if not isinstance(value, dict) or not isinstance(value.get("executive_summary"), str):
        raise FormalReportGenerationError("The narrative model returned an incomplete report")
    refs = {
        str(item["ref"])
        for item in [*list(snapshot.get("pages", [])), *list(snapshot.get("pdfs", []))]
    }
    for key in ("key_findings", "opportunities", "action_plan"):
        items = value.get(key, [])
        if not isinstance(items, list):
            raise FormalReportGenerationError(f"The narrative field {key} must be a list")
        for item in items:
            if not isinstance(item, dict):
                raise FormalReportGenerationError(f"The narrative field {key} contains an invalid item")
            source_refs = item.get("source_refs")
            if not isinstance(source_refs, list) or not source_refs or not set(source_refs).issubset(refs):
                raise FormalReportGenerationError("The narrative contains an invalid evidence reference")
    value.setdefault("limitations", [])
    return value


def render_formal_report_pdf(
    *,
    snapshot: dict[str, Any],
    narrative: dict[str, Any],
    language: str,
    document_number: str,
    archive_version: int = 1,
) -> bytes:
    try:
        from weasyprint import HTML  # type: ignore[import-untyped]
    except ImportError as exc:  # pragma: no cover - exercised in the container image
        raise FormalReportGenerationError("WeasyPrint is not installed") from exc
    return HTML(
        string=_render_html(snapshot, narrative, language, document_number, archive_version)
    ).write_pdf()


def _render_html(
    snapshot: dict[str, Any],
    narrative: dict[str, Any],
    language: str,
    document_number: str,
    archive_version: int,
) -> str:
    labels = _labels(language)
    project = snapshot["project"]
    analysis = snapshot["analysis"]
    coverage = analysis["coverage"]
    pages = snapshot.get("pages", [])
    pdfs = snapshot.get("pdfs", [])
    thws_logo = _brand_asset("thws-logo.png")
    body = [
        "<section class='cover'><div class='cover-grid'><div class='brand-lockup'>"
        + (f"<img class='thws-logo' src='{thws_logo}' alt='THWS' />" if thws_logo else "<span class='thws-wordmark'>THWS</span>")
        + "<span class='brand-rule'></span><span class='geolyse-wordmark'>GEOlyse</span></div>"
        f"<p class='eyebrow'>Institutional intelligence report · {archive_version:02d}</p>"
        f"<h1>{_e(labels['title'])}</h1><div class='cover-project'>{_e(project['name'])}</div>"
        f"<p class='cover-domain'>{_e(project['domain'])}</p>"
        f"<div class='score-mark'><span>{_e(labels['project_score'])}</span><strong>{_e(_display(analysis['project_score']))}</strong><em>/ 100</em></div>"
        "<div class='cover-meta'>"
        f"<div><span>{_e(labels['document'])}</span><b>{_e(document_number)}</b></div>"
        f"<div><span>{_e(labels['generated'])}</span><b>{_e(datetime.now(timezone.utc).strftime('%d.%m.%Y'))}</b></div>"
        f"<div><span>{_e(labels['analysis_date'])}</span><b>{_e(str(analysis['completed_at']))}</b></div>"
        "</div></div><div class='cover-folio'>CONFIDENTIAL · GEO CONTENT ANALYSIS</div></section>",
        f"<section class='contents'><h1>{_e(labels['contents'])}</h1><ol class='toc'>" + "".join(
            f"<li><span>{index:02d}</span>{_e(item)}</li>" for index, item in enumerate(labels["sections"], start=1)
        ) + "</ol></section>",
        f"<h1>{_e(labels['executive_summary'])}</h1><p>{_e(narrative['executive_summary'])}</p>",
        f"<h1>{_e(labels['scope'])}</h1><table><tr><th>{_e(labels['metric'])}</th><th>{_e(labels['value'])}</th></tr>"
        f"<tr><td>{_e(labels['project_score'])}</td><td>{_e(_display(analysis['project_score']))}</td></tr>"
        f"<tr><td>{_e(labels['urls'])}</td><td>{coverage['urls_completed']} / {coverage['urls_total']}</td></tr>"
        f"<tr><td>{_e(labels['pdfs'])}</td><td>{coverage['pdfs_evaluated']} / {coverage['pdfs_total']}</td></tr>"
        f"<tr><td>{_e(labels['failed_sources'])}</td><td>{coverage['urls_failed'] + coverage['pdfs_failed']}</td></tr></table>",
        _evidence_section(labels['findings'], narrative.get('key_findings', [])),
        _evidence_section(labels['opportunities'], narrative.get('opportunities', [])),
        _action_section(labels['actions'], narrative.get('action_plan', []), labels),
        f"<h1>{_e(labels['limitations'])}</h1><ul>" + "".join(
            f"<li>{_e(item)}</li>" for item in narrative.get("limitations", [])
        ) + "</ul>",
        f"<h1>{_e(labels['methodology'])}</h1><p>{_e(labels['methodology_text'])}</p>",
        f"<section class='appendix'><h1>{_e(labels['appendix_pages'])}</h1>" + _source_table(pages, labels) + "</section>",
        f"<section class='appendix'><h1>{_e(labels['appendix_pdfs'])}</h1>" + _source_table(pdfs, labels) + "</section>",
    ]
    return (
        "<!doctype html><html lang='"
        + _e(language)
        + "'><head><meta charset='utf-8'><style>"
        + _css()
        + "</style></head><body>"
        + "".join(body)
        + "</body></html>"
    )


def _source_table(rows: Any, labels: dict[str, Any]) -> str:
    header = (
        f"<tr><th>{_e(labels['ref'])}</th><th>{_e(labels['source'])}</th>"
        f"<th>{_e(labels['status'])}</th><th>{_e(labels['score'])}</th>"
        f"<th>{_e(labels['issues'])}</th></tr>"
    )
    rendered = []
    for row in rows if isinstance(rows, list) else []:
        source_url = str(row["url"])
        rendered.append(
            f"<tr id='{_e(row['ref'])}'><td class='reference'>{_e(row['ref'])}</td>"
            f"<td><a class='source-title' href='{_e(source_url)}'>{_e(row.get('title') or _short_url(source_url))}</a>"
            f"<span class='url'>{_e(_short_url(source_url))}</span></td>"
            f"<td>{_e(row.get('evaluation_status') or row.get('status'))}</td><td>{_e(_display(row.get('score')))}</td>"
            f"<td>{_e(_source_issue(row, labels['no_issues'], labels['no_score']))}</td></tr>"
        )
    return "<table class='sources'>" + header + "".join(rendered) + "</table>"


def _evidence_section(title: str, items: Any) -> str:
    cards = []
    for item in items if isinstance(items, list) else []:
        if isinstance(item, dict):
            cards.append(
                f"<article><h2>{_e(item.get('title', ''))}</h2><p>{_e(item.get('analysis', ''))}</p>"
                f"<p class='refs'>{_reference_links(item.get('source_refs', []))}</p></article>"
            )
    return f"<h1>{_e(title)}</h1>" + "".join(cards)


def _action_section(title: str, items: Any, labels: dict[str, Any]) -> str:
    rows = []
    for item in items if isinstance(items, list) else []:
        if isinstance(item, dict):
            rows.append(
                f"<tr><td>{_e(item.get('priority', ''))}</td><td>{_e(item.get('action', ''))}</td>"
                f"<td>{_e(item.get('rationale', ''))}<br><span class='refs'>{_reference_links(item.get('source_refs', []))}</span></td></tr>"
            )
    return (
        f"<h1>{_e(title)}</h1><table><tr><th>{_e(labels['priority'])}</th>"
        f"<th>{_e(labels['action'])}</th><th>{_e(labels['rationale'])}</th></tr>{''.join(rows)}</table>"
    )


def _css() -> str:
    return """
      @page { size:A4; margin:20mm 18mm 19mm; @top-left { content:'THWS · GEOlyse'; color:#fa6423; font-family:sans-serif; font-size:7.5pt; font-weight:700; letter-spacing:.12em; } @top-right { content:'INSTITUTIONAL CONTENT INTELLIGENCE'; color:#5d6c7e; font-family:sans-serif; font-size:7pt; letter-spacing:.08em; } @bottom-center { content:'THWS GEOlyse  ·  ' counter(page) ' / ' counter(pages); color:#6f7c8b; font-family:sans-serif; font-size:7.5pt; } } @page:first { margin:0; @top-left { content:none } @top-right { content:none } @bottom-center { content:none } }
      *{box-sizing:border-box} body{color:#172331;font-family:'DejaVu Serif',serif;font-size:10pt;line-height:1.62} .cover{height:297mm;page-break-after:always;background:#fbfcfd;border-left:12mm solid #fa6423;position:relative;padding:25mm 25mm 20mm 22mm}.cover-grid{height:100%;display:flex;flex-direction:column}.brand-lockup{display:flex;align-items:center;gap:9pt}.thws-logo{width:44mm;height:auto;max-height:18mm;object-fit:contain;object-position:left center}.thws-wordmark,.geolyse-wordmark{font-family:sans-serif;font-size:16pt;font-weight:800;color:#fa6423}.geolyse-wordmark{color:#20384f;font-style:italic}.brand-rule{height:15pt;border-left:1pt solid #bdc8d1}.eyebrow{margin:43mm 0 10pt;color:#fa6423;font-family:sans-serif;font-size:8pt;font-weight:700;letter-spacing:.16em;text-transform:uppercase}.cover h1{max-width:130mm;margin:0;color:#172331;font-family:'DejaVu Serif',serif;font-size:30pt;line-height:1.13}.cover-project{margin-top:18pt;color:#fa6423;font-family:sans-serif;font-size:15pt;font-weight:700}.cover-domain{color:#617186;font-family:monospace;font-size:9pt}.score-mark{margin-top:26mm;display:flex;align-items:baseline;gap:6pt}.score-mark span{color:#64748b;font-family:sans-serif;font-size:8pt;letter-spacing:.1em;text-transform:uppercase}.score-mark strong{color:#172331;font-family:sans-serif;font-size:42pt;letter-spacing:-.06em}.score-mark em{color:#64748b;font-family:sans-serif;font-size:10pt;font-style:normal}.cover-meta{margin-top:auto;border-top:.75pt solid #cbd5df;display:grid;grid-template-columns:repeat(3,1fr);gap:12pt;padding-top:13pt}.cover-meta span{display:block;color:#708093;font-family:sans-serif;font-size:6.8pt;letter-spacing:.08em;text-transform:uppercase}.cover-meta b{display:block;margin-top:3pt;color:#263849;font-family:sans-serif;font-size:8pt}.cover-folio{position:absolute;right:10mm;bottom:12mm;color:#a8b3bc;font-family:sans-serif;font-size:6pt;letter-spacing:.14em;transform:rotate(-90deg);transform-origin:right bottom}
      h1{margin:29pt 0 11pt;color:#18354e;font-family:'DejaVu Serif',serif;font-size:20pt;line-height:1.2;page-break-after:avoid}h1:before{content:'';display:block;width:22pt;border-top:2pt solid #fa6423;margin-bottom:9pt}h2{margin:15pt 0 6pt;color:#263f55;font-family:sans-serif;font-size:11pt;letter-spacing:.01em;page-break-after:avoid}p{margin:0 0 10pt}article{margin:0 0 14pt;padding:9pt 12pt;border:1pt solid #dce3e9;border-left:3pt solid #fa6423;background:#fff;page-break-inside:avoid}article h2{margin-top:0}table{width:100%;margin:12pt 0 18pt;border-collapse:collapse;font-size:8.5pt}th{padding:6pt;background:#20384f;color:#fff;font-family:sans-serif;font-size:7pt;letter-spacing:.07em;text-align:left;text-transform:uppercase}td{padding:6pt;border-bottom:.4pt solid #d8e0e6;vertical-align:top}tr{page-break-inside:avoid}tr:nth-child(even){background:#f6f8fa}.contents{page-break-after:always}.toc{margin:18pt 0;padding:0;list-style:none}.toc li{display:flex;gap:13pt;padding:8pt 0;border-bottom:.35pt solid #d8e0e6;font-family:sans-serif;font-size:10pt}.toc span{min-width:20pt;color:#fa6423;font-size:8pt;font-weight:800}.appendix{break-before:page}.appendix h1{margin-top:0}.sources{font-size:7.4pt}.sources th:nth-child(1){width:12%}.sources th:nth-child(2){width:32%}.sources th:nth-child(3){width:14%}.sources th:nth-child(4){width:9%}.sources th:nth-child(5){width:33%}.reference,.refs{color:#fa6423;font-family:sans-serif;font-size:8pt;font-weight:700}.source-title{display:block;color:#20384f;font-family:sans-serif;font-size:7.8pt;font-weight:700;text-decoration:none}.url{display:block;margin-top:2pt;color:#718096;font-family:sans-serif;font-size:6.5pt;overflow-wrap:anywhere}a{color:#fa6423;text-decoration:none}ul{padding-left:16pt}li{margin-bottom:5pt}
    """


def _brand_asset(name: str) -> str | None:
    path = Path(__file__).resolve().parents[2] / "frontend" / "geoAnalysis" / "public" / "brand" / name
    try:
        return f"data:image/png;base64,{b64encode(path.read_bytes()).decode('ascii')}"
    except OSError:
        return None


def _labels(language: str) -> dict[str, Any]:
    if language == "de":
        return {
            "title": "Formeller Website-Analysebericht", "document": "Dokumentnummer",
            "version": "Archivversion", "generated": "Erstellt am",
            "analysis_date": "Analyse abgeschlossen", "contents": "Inhaltsverzeichnis",
            "sections": ["Management Summary", "Umfang und Datenqualität", "Zentrale Feststellungen", "Chancen", "Priorisierter Maßnahmenplan", "Einschränkungen", "Methodik", "Anhang A: Webseitenquellen", "Anhang B: PDF-Quellen"],
            "executive_summary": "Management Summary", "scope": "Umfang und Datenqualität",
            "metric": "Kennzahl", "value": "Wert", "project_score": "Projektbewertung",
            "urls": "Erfolgreich verarbeitete Webseiten", "pdfs": "Bewertete PDF-Dokumente",
            "failed_sources": "Nicht verfügbare Quellen", "findings": "Zentrale Feststellungen",
            "opportunities": "Chancen", "actions": "Priorisierter Maßnahmenplan",
            "limitations": "Einschränkungen", "methodology": "Methodik",
            "methodology_text": "Dieser Bericht basiert auf den zum angegebenen Analysezeitpunkt gespeicherten Crawl-, Extraktions-, Audit- und Bewertungsdaten. Nicht verfügbare Quellen werden als Einschränkung ausgewiesen.",
            "appendix_pages": "Anhang A: Webseitenquellen", "appendix_pdfs": "Anhang B: PDF-Quellen",
            "ref": "Referenz", "source": "Quelle", "status": "Status", "score": "Bewertung",
            "issues": "Festgestellte Punkte", "no_issues": "Keine expliziten Auffälligkeiten dokumentiert",
            "no_score": "Für diese Quelle liegt keine abgeschlossene Bewertung vor.",
            "priority": "Priorität", "action": "Maßnahme", "rationale": "Begründung",
        }
    return {
        "title": "Formal Website Analysis Report", "document": "Document number",
        "version": "Archive version", "generated": "Generated on", "analysis_date": "Analysis completed",
        "contents": "Contents",
        "sections": ["Executive Summary", "Scope and Data Quality", "Key Findings", "Opportunities", "Prioritized Action Plan", "Limitations", "Methodology", "Appendix A: Web Sources", "Appendix B: PDF Sources"],
        "executive_summary": "Executive Summary", "scope": "Scope and Data Quality",
        "metric": "Metric", "value": "Value", "project_score": "Project score",
        "urls": "Successfully processed web pages", "pdfs": "Evaluated PDF documents",
        "failed_sources": "Unavailable sources", "findings": "Key Findings",
        "opportunities": "Opportunities", "actions": "Prioritized Action Plan",
        "limitations": "Limitations", "methodology": "Methodology",
        "methodology_text": "This report is based on the crawl, extraction, audit and evaluation data persisted at the stated analysis time. Unavailable sources are disclosed as limitations.",
        "appendix_pages": "Appendix A: Web Sources", "appendix_pdfs": "Appendix B: PDF Sources",
        "ref": "Reference", "source": "Source", "status": "Status", "score": "Score",
        "issues": "Recorded issues", "no_issues": "No explicit issue recorded",
        "no_score": "No completed score is available for this source.",
        "priority": "Priority", "action": "Action", "rationale": "Rationale",
    }


def _session_report(report_id: UUID):
    from contextlib import contextmanager
    from infra.db.session import get_session

    @contextmanager
    def managed():
        with get_session() as session:
            report = FormalReportRepository.find_by_id(session, report_id)
            if report is None:
                raise FormalReportGenerationError("Formal report not found")
            yield report
    return managed()


def _file_name(snapshot: dict[str, Any], document_number: str, language: str) -> str:
    domain = str(snapshot["project"]["domain"]).replace(".", "-")
    return f"{document_number}-{domain}-{language}.pdf"


def _latest_snapshot_by_parent(items: Sequence[Any], parent_id: Any) -> dict[Any, Any]:
    latest: dict[Any, Any] = {}
    for item in items:
        latest.setdefault(parent_id(item), item)
    return latest


def _source_title(primary: str | None, secondary: str | None, url: str) -> str:
    for value in (primary, secondary):
        compact = _short(value, 180)
        if compact:
            return compact
    parsed = urlparse(url)
    path = parsed.path.rstrip("/")
    return path.rsplit("/", 1)[-1] or parsed.netloc or url


def _short_url(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.netloc.removeprefix("www.")
    parts = [part for part in parsed.path.split("/") if part]
    if not parts:
        return host
    suffix = "/".join(parts[-2:])
    return f"{host}/…/{suffix}" if len(parts) > 2 else f"{host}/{suffix}"


def _source_issue(row: dict[str, Any], no_issues: str, no_score: str) -> str:
    gaps = [item for item in row.get("gaps", []) if isinstance(item, str) and item.strip()]
    if gaps:
        return " · ".join(gaps[:2])
    error = _short(row.get("error"), 320)
    if error:
        return error
    recommendations = [
        item for item in row.get("recommendations", []) if isinstance(item, str) and item.strip()
    ]
    if recommendations:
        return " · ".join(recommendations[:2])
    if row.get("score") is None:
        return no_score
    return no_issues


def _strings(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    result = []
    for item in value:
        if isinstance(item, str):
            result.append(_short(item, 500) or "")
        elif isinstance(item, dict):
            result.append(_short(str(item.get("recommendation") or item.get("reason") or ""), 500) or "")
    return [item for item in result if item]


def _short(value: object, limit: int) -> str | None:
    if not isinstance(value, str):
        return None
    value = " ".join(value.split())
    return value[:limit] if value else None


def _number(value: object) -> float | int | None:
    return value if isinstance(value, (int, float)) else None


def _datetime(value: datetime) -> str:
    return value.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _safe_error(value: str) -> str:
    return " ".join(value.split())[:1000]


def _display(value: object) -> str:
    return "—" if value is None else str(value)


def _e(value: object) -> str:
    return html.escape(str(value), quote=True)


def _reference_links(value: object) -> str:
    if not isinstance(value, list):
        return ""
    return ", ".join(
        f"<a href='#{_e(reference)}'>{_e(reference)}</a>" for reference in value if isinstance(reference, str)
    )


def _total_generation_usage(generations: list[Any]) -> NarrativeGenerationUsage:
    costs = [generation.estimated_cost for generation in generations if generation.estimated_cost is not None]
    return NarrativeGenerationUsage(
        input_tokens=sum(int(generation.input_tokens or 0) for generation in generations),
        output_tokens=sum(int(generation.output_tokens or 0) for generation in generations),
        thinking_tokens=sum(int(generation.thinking_tokens or 0) for generation in generations),
        total_tokens=sum(int(generation.total_tokens or 0) for generation in generations),
        estimated_cost=sum(costs, Decimal("0")) if costs else None,
        cost_currency=generations[-1].cost_currency if generations else None,
    )
