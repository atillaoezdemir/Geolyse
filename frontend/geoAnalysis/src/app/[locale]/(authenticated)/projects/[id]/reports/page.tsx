"use client";

import { Download, Eye, FileText, Languages, LoaderCircle, RefreshCw } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useMemo, useState } from "react";

import { createFormalReport, downloadFormalReport, getFormalReports, previewFormalReport } from "@/api/reports";
import { listProjectPipelineRuns } from "@/api/pipelines";
import type { FormalReportLanguage, PipelineRun } from "@/api/types";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { useResource } from "@/hooks/use-resource";

export default function FormalReportsPage() {
  const { id, locale } = useParams<{ id: string; locale: string }>();
  const reports = useResource(useCallback(() => getFormalReports(id), [id]), Boolean(id));
  const runs = useResource<PipelineRun[]>(
    useCallback(() => listProjectPipelineRuns(id), [id]),
    Boolean(id),
  );
  const [language, setLanguage] = useState<FormalReportLanguage>("en");
  const [sourceRunId, setSourceRunId] = useState("");
  const [creating, setCreating] = useState(false);
  const completedRuns = useMemo(
    () => runs.data?.filter((run) => run.status === "SUCCEEDED" && run.pipeline !== "formal-report") ?? [],
    [runs.data],
  );
  const active = reports.data?.some((report) => report.status === "queued" || report.status === "generating") ?? false;
  const german = locale === "de";

  useEffect(() => {
    if (!sourceRunId && completedRuns[0]) setSourceRunId(completedRuns[0].id);
  }, [completedRuns, sourceRunId]);

  useEffect(() => {
    if (!active) return;
    const timer = window.setInterval(() => void reports.reload(), 4000);
    return () => window.clearInterval(timer);
  }, [active, reports]);

  async function generate() {
    if (!sourceRunId) return;
    setCreating(true);
    try {
      await createFormalReport(id, sourceRunId, language);
      await reports.reload();
    } catch (error) {
      alert(error instanceof Error ? error.message : "Could not create the report.");
    } finally {
      setCreating(false);
    }
  }

  if (reports.isLoading || reports.error || !reports.data || runs.isLoading || runs.error || !runs.data) {
    return (
      <ResourceState
        loading={reports.isLoading || runs.isLoading}
        error={reports.error || runs.error}
        onRetry={() => { void reports.reload(); void runs.reload(); }}
      />
    );
  }

  return (
    <div className="w-full space-y-5 pb-8">
      <header className="rounded-3xl border bg-card p-6 shadow-sm md:p-7">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <p className="text-sm font-semibold text-primary">GEOlyse</p>
            <h1 className="mt-1 text-3xl font-semibold tracking-tight">
              {german ? "Formelle Berichte" : "Formal reports"}
            </h1>
            <p className="mt-2 max-w-2xl text-sm text-muted-foreground">
              {german
                ? "Unveränderliche, belegte PDF-Berichte aus abgeschlossenen Analysen."
                : "Immutable, evidence-based PDF reports from completed analyses."}
            </p>
          </div>
          <Link href={`/${locale}/projects/${id}/history`} className="rounded-xl border px-4 py-2 text-sm font-semibold hover:bg-muted">
            {german ? "Analyseverlauf" : "Analysis history"}
          </Link>
        </div>
      </header>

      <section className="rounded-3xl border bg-card p-6 shadow-sm">
        <div className="flex flex-wrap items-end justify-between gap-4">
          <div>
            <h2 className="flex items-center gap-2 text-lg font-semibold">
              <FileText size={18} className="text-primary" />
              {german ? "Neuen Bericht erstellen" : "Create a formal report"}
            </h2>
            <p className="mt-2 text-sm text-muted-foreground">
              {german
                ? "Wählen Sie eine abgeschlossene Analyse und die Berichtssprache."
                : "Choose a completed analysis and the report language."}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <select
              value={sourceRunId}
              onChange={(event) => setSourceRunId(event.target.value)}
              disabled={!completedRuns.length}
              className="max-w-60 rounded-xl border bg-background px-3 py-2 text-sm"
              aria-label={german ? "Quellanalyse" : "Source analysis"}
            >
              {completedRuns.length ? completedRuns.map((run) => (
                <option key={run.id} value={run.id}>
                  {formatTimestamp(run.completed_at || run.started_at, locale)}
                </option>
              )) : <option value="">{german ? "Keine Analyse verfügbar" : "No analysis available"}</option>}
            </select>
            <Languages size={17} className="text-muted-foreground" />
            <select
              value={language}
              onChange={(event) => setLanguage(event.target.value as FormalReportLanguage)}
              className="rounded-xl border bg-background px-3 py-2 text-sm"
              aria-label={german ? "Berichtssprache" : "Report language"}
            >
              <option value="en">English</option>
              <option value="de">Deutsch</option>
            </select>
            <button
              disabled={!sourceRunId || creating}
              onClick={() => void generate()}
              className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2 text-sm font-semibold text-primary-foreground disabled:opacity-50"
            >
              {creating ? <LoaderCircle size={16} className="animate-spin" /> : <FileText size={16} />}
              {german ? "Erstellen" : "Generate"}
            </button>
          </div>
        </div>
      </section>

      <section className="overflow-hidden rounded-3xl border bg-card shadow-sm">
        <div className="flex items-center justify-between border-b px-6 py-5">
          <div>
            <h2 className="text-lg font-semibold">{german ? "Berichtsarchiv" : "Report archive"}</h2>
            <p className="mt-1 text-sm text-muted-foreground">
              {german ? "Die neueste Version wird zuerst angezeigt." : "The latest version is shown first."}
            </p>
          </div>
          <button onClick={() => void reports.reload()} className="rounded-xl border p-2 hover:bg-muted" aria-label="Refresh">
            <RefreshCw size={16} />
          </button>
        </div>
        {reports.data.length ? (
          <div className="divide-y">
            {reports.data.map((report) => (
              <div key={report.id} className="flex flex-wrap items-center justify-between gap-4 px-6 py-5">
                <div>
                  <p className="font-semibold">{report.document_number} · v{report.archive_version}</p>
                  <p className="mt-1 text-xs text-muted-foreground">
                    {report.language.toUpperCase()} · {formatTimestamp(report.generated_at || report.created_at, locale)}
                  </p>
                  {report.error_message ? <p className="mt-2 text-xs text-destructive">{report.error_message}</p> : null}
                </div>
                <div className="flex items-center gap-3">
                  <span className={`rounded-full px-3 py-1 text-xs font-semibold ${statusClass(report.status)}`}>
                    {report.status}
                  </span>
                  {report.preview_url ? (
                    <button
                      onClick={() => void previewFormalReport(report)}
                      className="inline-flex items-center gap-2 rounded-xl border px-3 py-2 text-sm font-semibold hover:bg-muted"
                    >
                      <Eye size={15} /> {german ? "Vorschau" : "Preview"}
                    </button>
                  ) : null}
                  {report.download_url ? (
                    <button
                      onClick={() => void downloadFormalReport(id, report)}
                      className="inline-flex items-center gap-2 rounded-xl border px-3 py-2 text-sm font-semibold hover:bg-muted"
                    >
                      <Download size={15} /> PDF
                    </button>
                  ) : null}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <p className="px-6 py-12 text-center text-sm text-muted-foreground">
            {german ? "Noch keine formellen Berichte erstellt." : "No formal reports have been generated yet."}
          </p>
        )}
      </section>
    </div>
  );
}

function statusClass(status: string) {
  if (status === "completed") return "bg-emerald-500/15 text-emerald-700";
  if (status === "failed") return "bg-destructive/10 text-destructive";
  return "bg-amber-500/15 text-amber-700";
}
