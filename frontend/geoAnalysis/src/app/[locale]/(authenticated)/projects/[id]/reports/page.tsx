"use client";

import {
  CheckCircle2,
  CircleAlert,
  Clock3,
  Download,
  Eye,
  FilePlus2,
  FileText,
  History,
  Languages,
  LoaderCircle,
  RefreshCw,
} from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useMemo, useState } from "react";

import {
  createFormalReport,
  downloadFormalReport,
  getFormalReports,
  previewFormalReport,
} from "@/api/reports";
import { listProjectPipelineRuns } from "@/api/pipelines";
import type { FormalReport, FormalReportLanguage, PipelineRun } from "@/api/types";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { AppSelect } from "@/components/ui/app-select";
import { useResource } from "@/hooks/use-resource";
import { cn } from "@/lib/utils";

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
    () =>
      runs.data?.filter(
        (run) => run.status === "SUCCEEDED" && run.pipeline !== "formal-report",
      ) ?? [],
    [runs.data],
  );
  const active =
    reports.data?.some(
      (report) => report.status === "queued" || report.status === "generating",
    ) ?? false;
  const german = locale === "de";

  const data: FormalReport[] = reports.data ?? [];
  const completedCount = data.filter((r) => r.status === "completed").length;
  const activeCount = data.filter((r) => r.status === "generating" || r.status === "queued").length;
  const failedCount = data.filter((r) => r.status === "failed").length;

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

  if (
    reports.isLoading ||
    reports.error ||
    !reports.data ||
    runs.isLoading ||
    runs.error ||
    !runs.data
  ) {
    return (
      <ResourceState
        loading={reports.isLoading || runs.isLoading}
        error={reports.error || runs.error}
        onRetry={() => {
          void reports.reload();
          void runs.reload();
        }}
      />
    );
  }

  return (
    <div className="w-full space-y-5 pb-8">
      {/* Header */}
      <header className="rounded-3xl border bg-card p-6 shadow-sm md:p-7 flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-sm font-semibold text-primary">
            {german ? "GEOlyse · Berichtsverwaltung" : "GEOlyse · Report Management"}
          </p>
          <h1 className="mt-1 text-3xl font-semibold tracking-tight text-foreground">
            {german ? "Formelle Berichte" : "Formal reports"}
          </h1>
          <p className="mt-2 max-w-2xl text-sm text-muted-foreground">
            {german
              ? "Unveränderliche, evidenzbasierte PDF-Berichte aus abgeschlossenen Projektanalysen."
              : "Immutable, evidence-based PDF reports from completed project analyses."}
          </p>
        </div>
        <Link
          href={`/${locale}/projects/${id}/history`}
          className="inline-flex items-center gap-2 rounded-xl border bg-background px-4 py-2.5 text-sm font-semibold text-foreground hover:bg-muted transition cursor-pointer shadow-xs"
        >
          <History size={15} className="text-muted-foreground" />
          {german ? "Analyseverlauf" : "Analysis history"}
        </Link>
      </header>

      {/* KPI Section */}
      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <KpiCard
          icon={FileText}
          label={german ? "Gesamte Berichte" : "Total reports"}
          value={data.length}
          detail={german ? "Archivierte Versionen" : "Archived report versions"}
        />
        <KpiCard
          icon={CheckCircle2}
          label={german ? "Abgeschlossen" : "Completed"}
          value={completedCount}
          detail={german ? "Erfolgreich generiert" : "Successfully generated"}
          tone="success"
        />
        <KpiCard
          icon={LoaderCircle}
          label={german ? "In Bearbeitung" : "Processing"}
          value={activeCount}
          detail={german ? "In Warteschlange oder Erstellung" : "Queued or generating"}
          tone={activeCount > 0 ? "amber" : "default"}
        />
        <KpiCard
          icon={CircleAlert}
          label={german ? "Fehlgeschlagen" : "Failed"}
          value={failedCount}
          detail={german ? "Erfordert Prüfung" : "Failed generation attempts"}
          tone={failedCount > 0 ? "danger" : "default"}
        />
      </section>

      {/* Report Generator Card */}
      <section className="rounded-3xl border bg-card p-6 shadow-sm md:p-7">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-center lg:justify-between">
          <div className="max-w-xl">
            <div className="inline-flex items-center gap-2 rounded-xl bg-primary/10 px-3 py-1 text-xs font-semibold text-primary mb-3">
              <FilePlus2 size={14} />
              {german ? "Neuer PDF-Export" : "New PDF export"}
            </div>
            <h2 className="text-xl font-semibold tracking-tight">
              {german ? "Formellen Bericht generieren" : "Generate formal report"}
            </h2>
            <p className="mt-1.5 text-sm text-muted-foreground">
              {german
                ? "Wählen Sie eine abgeschlossene Quellanalyse und die Zielsprache, um einen evidenzbasierten PDF-Report zu erstellen."
                : "Select a completed source analysis and target language to create an evidence-backed PDF report."}
            </p>
          </div>

          <div className="flex flex-col sm:flex-row items-stretch sm:items-end gap-3.5">
            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-muted-foreground uppercase tracking-wider block">
                {german ? "Quellanalyse" : "Source analysis"}
              </label>
              <AppSelect
                value={sourceRunId}
                onValueChange={setSourceRunId}
                disabled={!completedRuns.length}
                className="w-full sm:min-w-[240px]"
                ariaLabel={german ? "Quellanalyse" : "Source analysis"}
                options={
                  completedRuns.length
                    ? completedRuns.map((run) => ({
                        value: run.id,
                        label: `${formatTimestamp(run.completed_at || run.started_at, locale)}`,
                      }))
                    : [
                        {
                          value: "",
                          label: german ? "Keine Analyse verfügbar" : "No analysis available",
                        },
                      ]
                }
              />
            </div>

            <div className="space-y-1.5">
              <label className="text-xs font-semibold text-muted-foreground uppercase tracking-wider flex items-center gap-1.5">
                <Languages size={13} />
                {german ? "Sprache" : "Language"}
              </label>
              <AppSelect
                value={language}
                onValueChange={(value) => setLanguage(value as FormalReportLanguage)}
                className="w-full sm:w-36"
                ariaLabel={german ? "Berichtssprache" : "Report language"}
                options={[
                  { value: "en", label: "🇬🇧 English" },
                  { value: "de", label: "🇩🇪 Deutsch" },
                ]}
              />
            </div>

            <button
              type="button"
              disabled={!sourceRunId || creating}
              onClick={() => void generate()}
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-sm font-semibold text-primary-foreground shadow-sm hover:bg-primary/90 transition cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed h-[42px]"
            >
              {creating ? (
                <>
                  <LoaderCircle size={16} className="animate-spin" />
                  <span>{german ? "Erstellen…" : "Generating…"}</span>
                </>
              ) : (
                <>
                  <FileText size={16} />
                  <span>{german ? "Bericht erstellen" : "Generate report"}</span>
                </>
              )}
            </button>
          </div>
        </div>
      </section>

      {/* Report Archive Table */}
      <section className="overflow-hidden rounded-3xl border bg-card shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-4 border-b px-6 py-5">
          <div>
            <h2 className="text-lg font-semibold">
              {german ? "Berichtsarchiv" : "Report archive"}
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">
              {german
                ? "Alle generierten PDF-Berichte mit Versionierung, Status und Vorschau."
                : "All generated PDF reports with versioning, status, and preview."}
            </p>
          </div>
          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={() => void reports.reload()}
              className="inline-flex items-center gap-1.5 rounded-xl border bg-background px-3 py-1.5 text-xs font-semibold text-muted-foreground transition hover:text-foreground cursor-pointer"
            >
              <RefreshCw size={12} className={reports.isLoading ? "animate-spin" : ""} />
              {german ? "Aktualisieren" : "Refresh"}
            </button>
            <span className="text-sm text-muted-foreground ml-1">
              {data.length} {german ? "gesamt" : "total"}
            </span>
          </div>
        </div>

        {data.length ? (
          <div className="overflow-x-auto">
            <table className="min-w-[840px] w-full text-left">
              <thead className="bg-muted/35 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                <tr>
                  <th className="px-6 py-3.5">{german ? "Dokument" : "Document"}</th>
                  <th className="px-4 py-3.5">{german ? "Sprache" : "Language"}</th>
                  <th className="px-4 py-3.5">Status</th>
                  <th className="px-4 py-3.5">{german ? "Erstellt am" : "Generated at"}</th>
                  <th className="px-6 py-3.5 text-right">{german ? "Aktionen" : "Actions"}</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {data.map((report) => {
                  const isCompleted = report.status === "completed";
                  const isFailed = report.status === "failed";

                  return (
                    <tr key={report.id} className="transition-colors hover:bg-muted/20">
                      <td className="px-6 py-4">
                        <div className="flex items-start gap-3.5">
                          <div
                            className={cn(
                              "mt-0.5 flex size-9 shrink-0 items-center justify-center rounded-xl border",
                              isCompleted
                                ? "border-emerald-500/20 bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                                : isFailed
                                  ? "border-destructive/20 bg-destructive/10 text-destructive"
                                  : "border-amber-500/20 bg-amber-500/10 text-amber-600 dark:text-amber-400",
                            )}
                          >
                            <FileText size={17} />
                          </div>
                          <div>
                            <div className="flex items-center gap-2">
                              <span className="font-semibold text-sm text-foreground">
                                {report.document_number}
                              </span>
                              <span className="inline-flex items-center rounded-md border bg-muted/60 px-1.5 py-0.5 text-[11px] font-semibold text-muted-foreground">
                                v{report.archive_version}
                              </span>
                            </div>
                            {report.file_name ? (
                              <p className="mt-0.5 text-xs text-muted-foreground font-mono">
                                {report.file_name}
                              </p>
                            ) : null}
                            {report.error_message ? (
                              <div className="mt-2 flex items-start gap-1.5 rounded-lg border border-destructive/30 bg-destructive/5 p-2 text-xs text-destructive">
                                <CircleAlert size={14} className="mt-0.5 shrink-0" />
                                <span>{report.error_message}</span>
                              </div>
                            ) : null}
                          </div>
                        </div>
                      </td>

                      <td className="px-4 py-4">
                        <span className="inline-flex items-center gap-1 rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-foreground">
                          {report.language === "de" ? "🇩🇪 DE" : "🇬🇧 EN"}
                        </span>
                      </td>

                      <td className="px-4 py-4">
                        <StatusBadge status={report.status} german={german} />
                      </td>

                      <td className="px-4 py-4 text-xs font-medium text-muted-foreground whitespace-nowrap">
                        {formatTimestamp(report.generated_at || report.created_at, locale)}
                      </td>

                      <td className="px-6 py-4 text-right">
                        <div className="flex items-center justify-end gap-2">
                          {report.preview_url ? (
                            <button
                              type="button"
                              onClick={() => void previewFormalReport(report)}
                              className="inline-flex items-center gap-1.5 rounded-xl border bg-background px-3 py-1.5 text-xs font-semibold text-foreground hover:bg-muted transition cursor-pointer shadow-xs"
                            >
                              <Eye size={13} className="text-muted-foreground" />
                              {german ? "Vorschau" : "Preview"}
                            </button>
                          ) : null}
                          {report.download_url ? (
                            <button
                              type="button"
                              onClick={() => void downloadFormalReport(id, report)}
                              className="inline-flex items-center gap-1.5 rounded-xl border border-primary/30 bg-primary/10 px-3 py-1.5 text-xs font-semibold text-primary hover:bg-primary hover:text-primary-foreground transition cursor-pointer shadow-xs"
                            >
                              <Download size={13} />
                              {german ? "PDF laden" : "PDF"}
                            </button>
                          ) : null}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="px-6 py-16 text-center">
            <div className="mx-auto flex size-12 items-center justify-center rounded-2xl border border-dashed bg-muted/20 text-muted-foreground mb-3">
              <FileText size={22} />
            </div>
            <p className="text-sm font-semibold text-foreground">
              {german
                ? "Noch keine formellen Berichte erstellt"
                : "No formal reports generated yet"}
            </p>
            <p className="mt-1 text-xs text-muted-foreground max-w-sm mx-auto">
              {german
                ? "Starten Sie oben eine Berichtserstellung, um einen offiziellen PDF-Export zu generieren."
                : "Start a report generation above to create an official evidence-based PDF export."}
            </p>
          </div>
        )}
      </section>
    </div>
  );
}

function StatusBadge({ status, german }: { status: string; german: boolean }) {
  if (status === "completed") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/10 px-2.5 py-1 text-xs font-semibold text-emerald-700 dark:text-emerald-300">
        <CheckCircle2 size={13} />
        {german ? "Abgeschlossen" : "Completed"}
      </span>
    );
  }
  if (status === "failed") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-destructive/10 px-2.5 py-1 text-xs font-semibold text-destructive">
        <CircleAlert size={13} />
        {german ? "Fehlgeschlagen" : "Failed"}
      </span>
    );
  }
  if (status === "generating") {
    return (
      <span className="inline-flex items-center gap-1.5 rounded-full bg-primary/10 px-2.5 py-1 text-xs font-semibold text-primary">
        <LoaderCircle size={13} className="animate-spin" />
        {german ? "Wird generiert…" : "Generating…"}
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1.5 rounded-full bg-muted px-2.5 py-1 text-xs font-semibold text-muted-foreground">
      <Clock3 size={13} />
      {german ? "In Warteschlange" : "Queued"}
    </span>
  );
}

function KpiCard({
  icon: Icon,
  label,
  value,
  detail,
  tone = "default",
}: {
  icon: typeof FileText;
  label: string;
  value: number;
  detail: string;
  tone?: "default" | "success" | "danger" | "amber";
}) {
  return (
    <article
      className={cn(
        "rounded-2xl border bg-card p-5 shadow-sm",
        tone === "success" && "border-emerald-500/30",
        tone === "danger" && "border-destructive/30",
        tone === "amber" && "border-amber-500/30",
      )}
    >
      <Icon
        size={18}
        className={
          tone === "success"
            ? "text-emerald-600 dark:text-emerald-400"
            : tone === "danger"
              ? "text-destructive"
              : tone === "amber"
                ? "text-amber-600 dark:text-amber-400"
                : "text-primary"
        }
      />
      <p className="mt-4 text-sm text-muted-foreground">{label}</p>
      <p className="mt-1 text-3xl font-semibold">{value}</p>
      <p className="mt-2 text-xs text-muted-foreground">{detail}</p>
    </article>
  );
}
