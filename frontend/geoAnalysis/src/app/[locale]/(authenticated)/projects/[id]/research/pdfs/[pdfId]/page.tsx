"use client";

import { useCallback, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { ArrowLeft, Bot, CircleAlert, ExternalLink, FileText, Files, ScanText, Sparkles } from "lucide-react";
import Link from "next/link";

import { triggerProjectAnalysis } from "@/api/pipelines";
import { getProjectReportPdfDetail } from "@/api/reports";
import type { ReportPdfEvaluation, ReportRecommendation } from "@/api/types";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { useResource } from "@/hooks/use-resource";
import { activeRunFromError } from "@/lib/pipeline-runs";
import { cn } from "@/lib/utils";

function cleanPdfTitle(title: string | null | undefined, fileName: string | null | undefined, url: string): string {
  if (title && title.trim() && title.toLowerCase() !== "untitled pdf") return title;
  if (fileName && fileName.trim()) return fileName;
  try {
    const urlObj = new URL(url);
    const last = urlObj.pathname.split("/").filter(Boolean).pop();
    if (last) {
      return decodeURIComponent(last.replace(/\.pdf$/i, ""));
    }
  } catch {
    // fallback
  }
  return title || "PDF Document";
}

export default function PdfDetailPage() {
  const { id, pdfId, locale } = useParams<{ id: string; pdfId: string; locale: string }>();
  const isDe = locale === "de";
  const router = useRouter();
  const [starting, setStarting] = useState(false);
  const [startError, setStartError] = useState<string | null>(null);
  const loadDocument = useCallback(() => getProjectReportPdfDetail(id, pdfId), [id, pdfId]);
  const document = useResource(loadDocument, Boolean(id && pdfId));
  if (document.isLoading || document.error || !document.data) return <ResourceState loading={document.isLoading} error={document.error} onRetry={document.reload} />;
  const pdf = document.data;
  const evaluation = pdf.evaluation;

  async function startProjectAnalysis() {
    setStarting(true);
    setStartError(null);
    try {
      const run = await triggerProjectAnalysis(id);
      router.push(`/${locale}/projects/${id}/analysis/${run.id}`);
    } catch (reason) {
      const activeRun = activeRunFromError(reason);
      if (activeRun) router.push(`/${locale}/projects/${id}/analysis/${activeRun.id}`);
      else setStartError(reason instanceof Error ? reason.message : (isDe ? "Analyse konnte nicht gestartet werden." : "Analysis could not be started."));
    } finally {
      setStarting(false);
    }
  }

  const title = cleanPdfTitle(pdf.title, pdf.file_name, pdf.url);

  return <div className="w-full space-y-6">
    <Link href={`/${locale}/projects/${id}/research?tab=pdfs`} className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-primary"><ArrowLeft size={16} />{isDe ? "Zurück zur PDF-Bibliothek" : "Back to PDF library"}</Link>
    <header className="rounded-3xl border bg-card p-7 shadow-sm"><div className="flex flex-wrap items-start justify-between gap-5"><div className="min-w-0"><p className="text-sm font-medium text-primary">{isDe ? "PDF-Dokumentenanalyse" : "PDF document analysis"}</p><h1 className="mt-1 break-words text-2xl font-semibold">{title}</h1><a className="mt-2 inline-flex max-w-full items-center gap-2 truncate text-sm text-muted-foreground hover:text-primary" href={pdf.url} target="_blank" rel="noreferrer">{pdf.url}<ExternalLink size={14} /></a><p className="mt-4 text-sm text-muted-foreground">{formatStatus(evaluation?.status || pdf.score_status, isDe)} · {formatTimestamp(pdf.fetched_at, locale)} · {isDe ? "Verlinkt auf" : "Referenced on"} {pdf.source_pages.length} {isDe ? (pdf.source_pages.length === 1 ? "Webseite" : "Webseiten") : (pdf.source_pages.length === 1 ? "web page" : "web pages")}</p></div><div className="min-w-40 rounded-2xl bg-primary px-6 py-4 text-center text-primary-foreground"><p className="text-5xl font-semibold">{formatScore(pdf.score)}</p><p className="mt-1 text-xs text-primary-foreground/75">{isDe ? "Gesamtbewertung des PDFs" : "Overall PDF score"}</p></div></div></header>
    <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
      <Kpi label={isDe ? "Extraktionsstatus" : "Extraction status"} value={formatStatus(pdf.document_status, isDe)} note={pdf.extraction_complete ? (isDe ? "Extraktion abgeschlossen" : "Extraction completed") : (isDe ? "Extraktion noch unvollständig" : "Extraction still incomplete")} tone={pdf.document_status === "failed" ? "danger" : "success"} />
      <Kpi label={isDe ? "Dokumentseiten" : "Document pages"} value={String(pdf.page_count ?? "—")} note={`${pdf.pages_with_tables.length} ${isDe ? "mit Tabellen" : "with tables"} · ${pdf.pages_with_columns.length} ${isDe ? "mit Spalten" : "with columns"}`} />
      <Kpi label={isDe ? "OCR-Abdeckung" : "OCR coverage"} value={`${pdf.pages_ocr_processed.length}/${pdf.page_count ?? "—"}`} note={pdf.pages_needing_ocr.length ? (isDe ? `${pdf.pages_needing_ocr.length} Seiten benötigen noch OCR` : `${pdf.pages_needing_ocr.length} pages still need OCR`) : (isDe ? "Keine OCR-Warteschlange" : "No pages await OCR")} tone={pdf.pages_needing_ocr.length ? "warning" : "success"} />
      <Kpi label={isDe ? "Verlinkt auf" : "Linked on"} value={`${pdf.source_pages.length} ${isDe ? (pdf.source_pages.length === 1 ? "Webseite" : "Webseiten") : (pdf.source_pages.length === 1 ? "web page" : "web pages")}`} note={isDe ? "Webseiten mit Links zu diesem PDF" : "Web pages linking to this PDF"} />
    </section>
    <section className="rounded-3xl border border-primary/20 bg-card p-6 shadow-sm"><p className="text-xs font-semibold tracking-wide text-primary">{isDe ? "BEWERTUNGS-ZUSAMMENFASSUNG" : "EVALUATION SUMMARY"}</p><p className="mt-3 text-base leading-7 text-foreground">{evaluation?.summary || pdf.error_message || (isDe ? "Noch keine abgeschlossene PDF-Bewertung vorhanden." : "No completed PDF evaluation is available yet.")}</p></section>
    {evaluation ? <PdfEvaluation evaluation={evaluation} isDe={isDe} /> : null}
    {startError ? <p className="rounded-xl border border-destructive/30 bg-destructive/5 p-4 text-sm text-destructive">{startError}</p> : null}
    <div className="grid gap-6 lg:grid-cols-2">
      <section className="rounded-3xl border bg-card p-6 shadow-sm">
        <div className="flex items-center justify-between gap-3">
          <h2 className="flex items-center gap-2 text-lg font-semibold"><ScanText className="text-primary" size={18} />{isDe ? "Extraktionsprofil" : "Extraction profile"}</h2>
          <span className="rounded-full bg-muted px-3 py-1 text-xs font-semibold">{formatStatus(pdf.document_status, isDe)}</span>
        </div>
        <dl className="mt-5 grid grid-cols-2 gap-5 text-sm">
          <Detail label={isDe ? "Dokumentseiten" : "Document pages"} value={String(pdf.page_count ?? "—")} />
          <Detail label={isDe ? "OCR-Seiten" : "OCR pages"} value={String(pdf.pages_ocr_processed.length)} />
          <Detail label={isDe ? "Extraktions-Konfidenz" : "Extraction confidence"} value={pdf.confidence === null ? "—" : `${Math.round(pdf.confidence * 100)}%`} />
          <Detail label={isDe ? "Inhaltstyp" : "Content type"} value={pdf.content_type || "—"} />
        </dl>
        <div className="mt-6">
          <h3 className="text-sm font-semibold">{isDe ? "Qualitätssignale" : "Quality signals"}</h3>
          <div className="mt-3 flex flex-wrap gap-2">
            <QualitySignal label={isDe ? "Text-Extraktion" : "Text extraction"} state={pdf.extraction_complete ? "good" : "warning"} detail={pdf.extraction_complete ? (isDe ? "Abgeschlossen" : "Completed") : (isDe ? "Unvollständig" : "Incomplete")} />
            <QualitySignal label="OCR" state={pdf.pages_needing_ocr.length ? "warning" : "good"} detail={pdf.pages_needing_ocr.length ? (isDe ? `${pdf.pages_needing_ocr.length} Seiten prüfen` : `${pdf.pages_needing_ocr.length} pages need review`) : (isDe ? "Keine ausstehend" : "No pages pending")} />
            <QualitySignal label="Layout" state={pdf.is_complex_layout ? "warning" : "good"} detail={pdf.is_complex_layout ? (isDe ? "Komplexes Layout" : "Complex layout") : (isDe ? "Standard-Layout" : "Standard layout")} />
            <QualitySignal label={isDe ? "Zeichensatz" : "Encoding"} state={pdf.has_encoding_issues ? "danger" : "good"} detail={pdf.has_encoding_issues ? (isDe ? "Fehler erkannt" : "Issues detected") : (isDe ? "Keine Probleme" : "No issues detected")} />
          </div>
        </div>
        <IssueList title={isDe ? "Extraktionsbefunde" : "Extraction findings"} items={[...(pdf.has_encoding_issues ? [isDe ? "Zeichenkodierungsprobleme festgestellt" : "Character encoding issues detected"] : []), ...(pdf.is_complex_layout ? [isDe ? "Komplexes PDF-Layout erkannt" : "Complex PDF layout detected"] : []), ...pdf.pages_needing_ocr.map((page) => isDe ? `OCR erforderlich auf Seite ${page}` : `OCR needed on page ${page}`), ...(evaluation?.extraction_quality_issues ?? [])]} />
        {pdf.error_message ? <p className="mt-5 rounded-xl border border-destructive/30 bg-destructive/5 p-3 text-sm text-destructive">{pdf.error_message}</p> : null}
      </section>
      <section className="rounded-3xl border bg-card p-6 shadow-sm">
        <div className="flex items-center justify-between gap-3">
          <h2 className="flex items-center gap-2 text-lg font-semibold"><Files className="text-primary" size={18} />{isDe ? "Verlinkende Webseiten" : "Referring web pages"}</h2>
          <span className="rounded-full bg-primary/10 px-3 py-1 text-xs font-semibold text-primary">{pdf.source_pages.length}</span>
        </div>
        <p className="mt-2 text-sm text-muted-foreground">{isDe ? "Webseiten in diesem Projekt, die Links zu diesem PDF enthalten." : "Web pages in this project that contain links to this PDF document."}</p>
        <div className="mt-4 space-y-3">
          {pdf.source_pages.map((source) => (
            <Link key={source.page_id} href={`/${locale}/projects/${id}/research/pages/${source.page_id}`} className="block rounded-xl border p-4 transition-colors hover:border-primary/30 hover:bg-primary/[0.03]">
              <p className="truncate text-sm font-medium">{source.title || source.url}</p>
              <p className="mt-1 truncate text-xs text-muted-foreground">{source.url}</p>
              {source.anchor_text ? <p className="mt-3 border-t pt-3 text-xs leading-5 text-muted-foreground">{isDe ? "Verlinkt als: " : "Linked as: "}<span className="text-foreground">{source.anchor_text}</span></p> : null}
            </Link>
          ))}
          {!pdf.source_pages.length ? <p className="rounded-xl bg-muted/50 p-4 text-sm text-muted-foreground">{isDe ? "Keine Quellseite aufgezeichnet." : "No source page is recorded."}</p> : null}
        </div>
      </section>
    </div>
    {!evaluation ? <section className="rounded-3xl border border-dashed bg-card p-6"><h2 className="flex items-center gap-2 text-lg font-semibold"><CircleAlert className="text-primary" size={18} />{isDe ? "PDF-Bewertung ist nicht verfügbar" : "PDF evaluation is not available"}</h2><p className="mt-2 max-w-2xl text-sm leading-6 text-muted-foreground">{isDe ? "Dieses PDF wurde noch nicht vollständig evaluiert. Starten Sie eine Projekt-Analyse, um Extraktions- und Empfehlungsdaten zu generieren." : "This PDF has not received a completed evaluation yet. Start a project analysis to collect extraction and recommendation data from the supported pipeline."}</p><button disabled={starting} type="button" onClick={() => void startProjectAnalysis()} className="mt-5 inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground disabled:opacity-50 cursor-pointer"><Bot size={16} />{starting ? (isDe ? "Wird gestartet…" : "Starting…") : (isDe ? "Projekt-Analyse starten" : "Start project analysis")}</button></section> : null}
    <section className="rounded-3xl border bg-card p-6 shadow-sm">
      <h2 className="flex items-center gap-2 text-lg font-semibold"><FileText className="text-primary" size={18} />{isDe ? "Technische Details" : "Technical details"}</h2>
      <dl className="mt-5 grid gap-5 text-sm sm:grid-cols-2 xl:grid-cols-4">
        <Detail label={isDe ? "Zuletzt abgerufen" : "Last fetched"} value={formatTimestamp(pdf.fetched_at, locale)} />
        <Detail label={isDe ? "Evaluierungsstatus" : "Evaluation status"} value={formatStatus(evaluation?.status || pdf.score_status, isDe)} />
        <Detail label={isDe ? "Dateigröße" : "File size"} value={pdf.content_length === null ? "—" : formatBytes(pdf.content_length)} />
        <Detail label={isDe ? "Finale URL" : "Final URL"} value={pdf.final_url || pdf.url} />
      </dl>
    </section>
  </div>;
}

function PdfEvaluation({ evaluation, isDe }: { evaluation: ReportPdfEvaluation; isDe: boolean }) {
  return (
    <section className="rounded-3xl border bg-card p-6 shadow-sm">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b pb-4">
        <div>
          <h2 className="flex items-center gap-2 text-lg font-semibold">
            <Sparkles className="text-primary" size={18} />
            {isDe ? "PDF-Evaluierung" : "PDF evaluation"}
          </h2>
          <p className="mt-1 text-sm text-muted-foreground">
            {isDe
              ? "Alle identifizierten Stärken, Lücken und Handlungsempfehlungen der letzten Evaluierung."
              : "All available strengths, gaps and recommendations from the latest completed evaluation."}
          </p>
        </div>
        <span className="rounded-full bg-emerald-500/15 px-3 py-1 text-sm font-semibold text-emerald-700 dark:text-emerald-300">
          {formatStatus(evaluation.status, isDe)}
        </span>
      </div>
      <div className="mt-5 grid gap-5 xl:grid-cols-3">
        <InsightList
          title={isDe ? "Stärken" : "Strengths"}
          items={evaluation.strengths}
          tone="success"
          empty={isDe ? "In dieser Evaluierung wurden keine Stärken zurückgegeben." : "No strengths were returned by this evaluation."}
        />
        <InsightList
          title={isDe ? "Lücken" : "Gaps"}
          items={evaluation.gaps}
          tone="warning"
          empty={isDe ? "In dieser Evaluierung wurden keine Lücken zurückgegeben." : "No gaps were returned by this evaluation."}
        />
        <RecommendationList recommendations={evaluation.recommendations} isDe={isDe} />
      </div>
    </section>
  );
}

function QualitySignal({ label, detail, state }: { label: string; detail: string; state: "good" | "warning" | "danger" }) { return <div className={cn("rounded-xl border px-3 py-2", state === "good" && "border-emerald-500/20 bg-emerald-500/10", state === "warning" && "border-amber-500/20 bg-amber-500/10", state === "danger" && "border-destructive/20 bg-destructive/10")}><p className="text-xs font-semibold">{label}</p><p className="mt-1 text-xs text-muted-foreground">{detail}</p></div>; }
function Kpi({ label, value, note, tone = "default" }: { label: string; value: string; note: string; tone?: "default" | "success" | "warning" | "danger" }) { return <article className={cn("rounded-2xl border bg-card p-5 shadow-sm", tone === "success" && "border-emerald-500/30", tone === "warning" && "border-amber-500/30", tone === "danger" && "border-destructive/30")}><p className="text-sm text-muted-foreground">{label}</p><p className={cn("mt-2 text-3xl font-semibold", tone === "success" && "text-emerald-600 dark:text-emerald-400", tone === "warning" && "text-amber-600 dark:text-amber-300", tone === "danger" && "text-destructive")}>{value}</p><p className="mt-2 text-xs text-muted-foreground">{note}</p></article>; }
function Detail({ label, value }: { label: string; value: string }) { return <div><dt className="text-xs text-muted-foreground">{label}</dt><dd className="mt-1 break-words font-medium">{value}</dd></div>; }
function InsightList({ title, items, tone, empty }: { title: string; items: string[]; tone: "success" | "warning"; empty: string }) { return <section><div className="flex items-center justify-between"><h3 className="text-sm font-semibold">{title}</h3><span className={cn("rounded-full px-2.5 py-1 text-xs font-semibold", tone === "success" ? "bg-emerald-500/15 text-emerald-700 dark:text-emerald-300" : "bg-amber-500/15 text-amber-700 dark:text-amber-300")}>{items.length}</span></div>{items.length ? <ul className="mt-3 grid gap-3 sm:grid-cols-2 xl:grid-cols-1">{items.map((item, index) => <li key={`${item}-${index}`} className={cn("flex min-h-20 gap-3 rounded-xl border p-4 text-sm leading-6", tone === "success" ? "border-emerald-500/20 bg-emerald-500/10" : "border-amber-500/20 bg-amber-500/10")}><span className="flex size-6 shrink-0 items-center justify-center rounded-full bg-card text-xs font-semibold">{index + 1}</span><span>{item}</span></li>)}</ul> : <p className="mt-3 rounded-xl bg-muted/50 p-4 text-sm text-muted-foreground">{empty}</p>}</section>; }
function RecommendationList({ recommendations, isDe }: { recommendations: ReportRecommendation[]; isDe: boolean }) {
  const unique = Array.from(new Map(recommendations.map((item) => [recommendationText(item).trim().toLocaleLowerCase(), item])).values());
  return (
    <section className="rounded-2xl border border-primary/20 bg-primary/[0.04] p-5">
      <h2 className="flex items-center gap-2 font-semibold">
        <Sparkles className="text-primary" size={18} />
        {isDe ? "Empfehlungen" : "Recommendations"}
      </h2>
      {unique.length ? (
        <ul className="mt-4 space-y-3">
          {unique.map((recommendation, index) => (
            <li key={`${recommendationText(recommendation)}-${index}`} className="rounded-xl border border-primary/10 bg-card p-4 text-sm">
              <p className="font-medium leading-6">{recommendationText(recommendation)}</p>
              {typeof recommendation !== "string" && recommendation.reason ? <p className="mt-2 leading-6 text-muted-foreground">{recommendation.reason}</p> : null}
              {typeof recommendation !== "string" && recommendation.priority ? (
                <span className="mt-3 inline-flex rounded-full bg-amber-500/10 px-2.5 py-1 text-xs font-semibold text-amber-700 dark:text-amber-300">
                  {formatPriority(recommendation.priority, isDe)}
                </span>
              ) : null}
            </li>
          ))}
        </ul>
      ) : (
        <p className="mt-3 text-sm text-muted-foreground">{isDe ? "Diese Evaluierung enthält keine umsetzbaren Empfehlungen." : "This evaluation contains no actionable recommendations."}</p>
      )}
    </section>
  );
}
function IssueList({ title, items }: { title: string; items: string[] }) { const unique = [...new Set(items)]; return unique.length ? <div className="mt-5"><h3 className="text-sm font-semibold">{title}</h3><ul className="mt-3 space-y-2">{unique.map((item) => <li key={item} className="rounded-xl bg-amber-500/10 px-3 py-2 text-sm">{item}</li>)}</ul></div> : null; }
function recommendationText(recommendation: ReportRecommendation): string { return typeof recommendation === "string" ? recommendation : recommendation.recommendation || recommendation.reason || "Recommendation"; }
function titleCase(value: string | null | undefined) { return (value ?? "—").replaceAll("_", " ").replace(/([a-z])([A-Z])/g, "$1 $2").replace(/\b\w/g, (letter) => letter.toUpperCase()); }
function formatStatus(value: string | null | undefined, isDe: boolean) {
  if (!value) return "—";
  const normalized = value.toLowerCase();
  if (isDe) {
    if (normalized === "done" || normalized === "completed") return "Abgeschlossen";
    if (normalized === "parsed") return "Geparst";
    if (normalized === "failed") return "Fehlgeschlagen";
    if (normalized === "pending") return "Ausstehend";
    if (normalized === "processing") return "In Bearbeitung";
  }
  return titleCase(value);
}
function formatPriority(value: string | null | undefined, isDe: boolean) {
  if (!value) return "—";
  const normalized = value.toLowerCase();
  if (isDe) {
    if (normalized === "high") return "Hoch";
    if (normalized === "medium") return "Mittel";
    if (normalized === "low") return "Niedrig";
  }
  return titleCase(value);
}
function formatScore(value: number | null) { return value === null ? "—" : Number.isInteger(value) ? String(value) : value.toFixed(1); }
function formatBytes(bytes: number) { if (bytes < 1024) return `${bytes} B`; if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`; return `${(bytes / (1024 * 1024)).toFixed(1)} MB`; }
