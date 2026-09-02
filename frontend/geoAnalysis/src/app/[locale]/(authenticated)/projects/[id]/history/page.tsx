"use client";

import {
  Activity,
  ArrowUpDown,
  CheckCircle2,
  CircleAlert,
  Clock3,
  LoaderCircle,
  RefreshCw,
  Square,
  Workflow,
} from "lucide-react";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { useTranslations } from "next-intl";

import { ApiError } from "@/api/client";
import { cancelPipelineRun, listProjectPipelineRuns, retryPipelineRun } from "@/api/pipelines";
import type { PipelineRun } from "@/api/types";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { useResource } from "@/hooks/use-resource";
import { cn } from "@/lib/utils";
import {
  canCancelPipelineStatus,
  canRetryPipelineRun,
  isActivePipelineStatus,
  retryWaitSeconds,
} from "@/lib/pipeline-runs";

type SortField = "created" | "status" | "urls" | "pdfs" | "pages" | "duration";

export default function ProjectHistoryPage() {
  const { id, locale } = useParams<{ id: string; locale: string }>();
  const router = useRouter();
  const pipelineT = useTranslations("pipelineRuns");
  const loadRuns = useCallback(() => listProjectPipelineRuns(id), [id]);
  const runs = useResource<PipelineRun[]>(loadRuns, Boolean(id));
  const [sort, setSort] = useState<{ field: SortField; direction: "asc" | "desc" }>({
    field: "created",
    direction: "desc",
  });
  const [cancellingId, setCancellingId] = useState<string | null>(null);
  const [retryingId, setRetryingId] = useState<string | null>(null);
  const [targetCancelRunId, setTargetCancelRunId] = useState<string | null>(null);

  const data = runs.data || [];
  const ordered = [...data].sort((left, right) => compareRuns(left, right, sort));

  const successful = data.filter((run) => run.status === "SUCCEEDED").length;
  const active = data.filter((run) => isActivePipelineStatus(run.status)).length;
  const failed = data.filter((run) => run.status === "FAILED" || run.status === "CANCELLED").length;

  // Auto-poll active pipeline runs every 4 seconds to sync status changes from Prefect
  useEffect(() => {
    if (active === 0) return;
    const interval = window.setInterval(() => {
      void runs.reload();
    }, 4000);
    return () => window.clearInterval(interval);
  }, [active, runs]);

  const executeCancel = async () => {
    if (!targetCancelRunId) return;
    try {
      setCancellingId(targetCancelRunId);
      await cancelPipelineRun(targetCancelRunId);
      await runs.reload();
      setTargetCancelRunId(null);
    } catch (err) {
      alert(err instanceof Error ? err.message : "Failed to cancel analysis");
    } finally {
      setCancellingId(null);
    }
  };

  const executeRetry = async (run: PipelineRun) => {
    try {
      setRetryingId(run.id);
      const retried = await retryPipelineRun(run.id);
      router.push(`/${locale}/projects/${id}/analysis/${retried.id}`);
    } catch (reason) {
      if (reason instanceof ApiError && reason.status === 429) {
        alert(pipelineT("retry_wait", { seconds: reason.retryAfterSeconds ?? 1 }));
      } else {
        alert(reason instanceof Error ? reason.message : pipelineT("retry_failed"));
      }
    } finally {
      setRetryingId(null);
    }
  };

  if (runs.isLoading || runs.error || !runs.data) {
    return (
      <ResourceState
        loading={runs.isLoading}
        error={runs.error}
        onRetry={runs.reload}
      />
    );
  }

  function toggle(field: SortField) {
    setSort((current) => ({
      field,
      direction:
        current.field === field && current.direction === "desc" ? "asc" : "desc",
    }));
  }

  return (
    <div className="w-full space-y-5 pb-8">
      <ConfirmDialog
        isOpen={Boolean(targetCancelRunId)}
        onClose={() => setTargetCancelRunId(null)}
        onConfirm={executeCancel}
        isLoading={Boolean(cancellingId)}
        title={locale === "de" ? "Analyse stoppen?" : "Stop analysis?"}
        description={
          locale === "de"
            ? "Möchten Sie diese laufende Analyse wirklich abbrechen? Bereits verarbeitete Daten bleiben erhalten."
            : "Are you sure you want to stop this running analysis? Any evaluated data will remain intact."
        }
        confirmLabel={locale === "de" ? "Durdur / Stoppen" : "Stop analysis"}
        cancelLabel={locale === "de" ? "Abbrechen" : "Cancel"}
        tone="danger"
      />

      <header className="rounded-3xl border bg-card p-6 shadow-sm md:p-7">
        <p className="text-sm font-semibold text-primary">
          {locale === "de" ? "Prozess-Historie" : "Project operations"}
        </p>
        <h1 className="mt-1 text-3xl font-semibold tracking-tight">
          {locale === "de" ? "Analyse-Verlauf" : "Analysis history"}
        </h1>
        <p className="mt-2 text-sm text-muted-foreground">
          {locale === "de"
            ? "Vergleichen Sie jede Analyse, deren verarbeitete Seiten und die benötigte Laufzeit."
            : "Compare every project analysis, its processing output and elapsed time."}
        </p>
      </header>

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Kpi
          icon={Workflow}
          label={locale === "de" ? "Gesamte Analysen" : "Total analyses"}
          value={data.length}
          detail={locale === "de" ? "Protokollierte Durchläufe" : "Recorded pipeline runs"}
        />
        <Kpi
          icon={CheckCircle2}
          label={locale === "de" ? "Erfolgreich" : "Succeeded"}
          value={successful}
          detail={locale === "de" ? "Ohne Fehler abgeschlossen" : "Completed without a run failure"}
          tone="success"
        />
        <Kpi
          icon={LoaderCircle}
          label={locale === "de" ? "Aktiv" : "Active"}
          value={active}
          detail={locale === "de" ? "Wartend oder in Verarbeitung" : "Queued or currently processing"}
          tone={active > 0 ? "default" : "default"}
        />
        <Kpi
          icon={CircleAlert}
          label={locale === "de" ? "Handlungsbedarf" : "Needs attention"}
          value={failed}
          detail={locale === "de" ? "Fehlgeschlagen oder abgebrochen" : "Failed or cancelled runs"}
          tone={failed ? "danger" : "default"}
        />
      </section>

      <section className="overflow-hidden rounded-3xl border bg-card shadow-sm">
        <div className="flex flex-wrap items-end justify-between gap-3 border-b px-6 py-5">
          <div>
            <h2 className="text-lg font-semibold">
              {locale === "de" ? "Analysedurchläufe" : "Analysis runs"}
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">
              {locale === "de"
                ? "Klicken Sie auf eine Spaltenüberschrift, um die Tabelle zu sortieren."
                : "Select a column title to sort the run history."}
            </p>
          </div>
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => void runs.reload()}
              className="inline-flex items-center gap-1.5 rounded-xl border bg-background px-3 py-1.5 text-xs font-semibold text-muted-foreground transition hover:text-foreground cursor-pointer"
            >
              <RefreshCw size={12} className={runs.isLoading ? "animate-spin" : ""} />
              {locale === "de" ? "Aktualisieren" : "Refresh"}
            </button>
            <span className="text-sm text-muted-foreground">
              {data.length} {locale === "de" ? "gesamt" : "total"}
            </span>
          </div>
        </div>

        {data.length ? (
          <div className="overflow-x-auto">
            <table className="min-w-[1120px] w-full text-left">
              <thead className="bg-muted/35 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                <tr>
                  <Head label={locale === "de" ? "Analyse" : "Analysis"} field="created" sort={sort} onSort={toggle} />
                  <Head label="Status" field="status" sort={sort} onSort={toggle} />
                  <Head label="URLs" field="urls" sort={sort} onSort={toggle} />
                  <Head label="PDFs" field="pdfs" sort={sort} onSort={toggle} />
                  <Head label={locale === "de" ? "Seiten" : "Pages"} field="pages" sort={sort} onSort={toggle} />
                  <Head label={locale === "de" ? "Dauer" : "Duration"} field="duration" sort={sort} onSort={toggle} />
                  <th className="px-4 py-3 text-center">{locale === "de" ? "Aktion" : "Action"}</th>
                  <th className="px-6 py-3 text-right">{locale === "de" ? "Gestartet" : "Started"}</th>
                </tr>
              </thead>
              <tbody>
                {ordered.map((run) => {
                  const isActive = isActivePipelineStatus(run.status);
                  const retryDelay = retryWaitSeconds(run);
                  return (
                    <tr
                      key={run.id}
                      className="border-t transition-colors hover:bg-muted/30"
                    >
                      <td className="px-6 py-4">
                        <Link
                          href={`/${locale}/projects/${id}/analysis/${run.id}`}
                          className="flex min-w-52 items-center gap-3"
                        >
                          <RunIcon status={run.status} />
                          <span>
                            <span className="block font-semibold hover:text-primary">
                              {title(run.pipeline)}
                            </span>
                            <span className="mt-0.5 block text-xs text-muted-foreground">
                              {run.attempt_number > 1
                                ? `Attempt ${run.attempt_number} · ${run.current_stage ? `Stage: ${title(run.current_stage)}` : "No stage reported"}`
                                : run.current_stage
                                ? `Stage: ${title(run.current_stage)}`
                                : "No stage reported"}
                            </span>
                          </span>
                        </Link>
                      </td>
                      <td className="px-4 py-4">
                        <Status status={run.status} locale={locale} />
                      </td>
                      <td className="px-4 py-4">
                        <ResultPair
                          primary={`${run.urls_processed}/${run.urls_discovered}`}
                          label={locale === "de" ? "Verarbeitet / Entdeckt" : "Processed / discovered"}
                        />
                      </td>
                      <td className="px-4 py-4">
                        <ResultPair
                          primary={String(run.pdfs_parsed)}
                          secondary={
                            run.pdfs_reused
                              ? `${run.pdfs_reused} ${locale === "de" ? "wiederverwendet" : "reused"}`
                              : undefined
                          }
                          label={locale === "de" ? "Neu geparst" : "Newly parsed"}
                        />
                      </td>
                      <td className="px-4 py-4">
                        <ResultPair
                          primary={String(run.pages_sent_to_llm)}
                          secondary={
                            run.pages_reused
                              ? `${run.pages_reused} ${locale === "de" ? "wiederverwendet" : "reused"}`
                              : undefined
                          }
                          label={locale === "de" ? "Bewertet" : "Evaluated"}
                        />
                      </td>
                      <td className="px-4 py-4">
                        <span className="inline-flex items-center gap-1.5 text-sm font-semibold">
                          <Clock3 size={14} className="text-primary" />
                          {duration(run.started_at, run.completed_at, isActive)}
                        </span>
                      </td>
                      <td className="px-4 py-4 text-center">
                        {canCancelPipelineStatus(run.status) ? (
                          <button
                            type="button"
                            disabled={cancellingId === run.id}
                            onClick={() => setTargetCancelRunId(run.id)}
                            className="inline-flex items-center gap-1.5 rounded-lg border border-destructive/40 bg-destructive/10 px-2.5 py-1 text-xs font-semibold text-destructive hover:bg-destructive hover:text-destructive-foreground transition cursor-pointer disabled:opacity-50"
                          >
                            <Square size={11} className="fill-current" />
                            {cancellingId === run.id
                              ? (locale === "de" ? "Stoppen…" : "Stopping…")
                              : (locale === "de" ? "Durdur" : "Stop")}
                          </button>
                        ) : canRetryPipelineRun(run) ? (
                          <button
                            type="button"
                            disabled={retryingId === run.id || retryDelay > 0}
                            onClick={() => void executeRetry(run)}
                            className="inline-flex items-center gap-1 rounded-lg border border-primary/30 bg-primary/5 px-2.5 py-1 text-xs font-semibold text-primary disabled:opacity-50"
                          >
                            {retryingId === run.id
                              ? pipelineT("retrying")
                              : retryDelay > 0
                                ? pipelineT("retry_in", { seconds: retryDelay })
                                : pipelineT("retry")}
                          </button>
                        ) : isActive ? (
                          <span className="text-xs font-medium text-muted-foreground">
                            {run.status === "CANCELLING" ? pipelineT("cancelling") : pipelineT("active")}
                          </span>
                        ) : (
                          <Link
                            href={`/${locale}/projects/${id}/analysis/${run.id}`}
                            className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-xs font-medium text-muted-foreground hover:bg-muted hover:text-foreground"
                          >
                            {locale === "de" ? "Details" : "Details"}
                          </Link>
                        )}
                      </td>
                      <td className="px-6 py-4 text-right">
                        <p className="text-sm font-medium">
                          {formatTimestamp(run.created_at)}
                        </p>
                        <p className="mt-0.5 text-xs text-muted-foreground">
                          {run.completed_at
                            ? `${locale === "de" ? "Beendet" : "Finished"} ${formatTimestamp(run.completed_at)}`
                            : locale === "de" ? "Nicht beendet" : "Not finished"}
                        </p>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="p-8 text-sm text-muted-foreground">
            {locale === "de"
              ? "Für dieses Projekt wurde noch keine Analyse gestartet."
              : "No analysis has been started for this project."}
          </p>
        )}
      </section>
    </div>
  );
}

function Head({
  label,
  field,
  sort,
  onSort,
}: {
  label: string;
  field: SortField;
  sort: { field: SortField; direction: string };
  onSort: (field: SortField) => void;
}) {
  const selected = sort.field === field;
  return (
    <th className="px-4 py-3 first:px-6">
      <button
        type="button"
        onClick={() => onSort(field)}
        className={cn(
          "inline-flex items-center gap-1.5 hover:text-foreground",
          selected && "text-primary",
        )}
      >
        <span>{label}</span>
        <ArrowUpDown
          size={13}
          className={selected ? "text-primary" : "text-muted-foreground"}
        />
        <span className="sr-only">Sort by {label}</span>
      </button>
    </th>
  );
}

function Kpi({
  icon: Icon,
  label,
  value,
  detail,
  tone = "default",
}: {
  icon: typeof Workflow;
  label: string;
  value: number;
  detail: string;
  tone?: "default" | "success" | "danger";
}) {
  return (
    <article
      className={cn(
        "rounded-2xl border bg-card p-5 shadow-sm",
        tone === "success" && "border-emerald-500/30",
        tone === "danger" && "border-destructive/30",
      )}
    >
      <Icon
        size={18}
        className={
          tone === "success"
            ? "text-emerald-600"
            : tone === "danger"
              ? "text-destructive"
              : "text-primary"
        }
      />
      <p className="mt-4 text-sm text-muted-foreground">{label}</p>
      <p className="mt-1 text-3xl font-semibold">{value}</p>
      <p className="mt-2 text-xs text-muted-foreground">{detail}</p>
    </article>
  );
}

function ResultPair({
  primary,
  secondary,
  label,
}: {
  primary: string;
  secondary?: string;
  label: string;
}) {
  return (
    <div>
      <p className="font-semibold tabular-nums">{primary}</p>
      <p
        className={cn(
          "mt-0.5 text-xs",
          secondary
            ? "text-emerald-700 dark:text-emerald-300"
            : "text-muted-foreground",
        )}
      >
        {secondary || label}
      </p>
    </div>
  );
}

function Status({ status, locale = "en" }: { status: string; locale?: string }) {
  const tone =
    status === "SUCCEEDED"
      ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-300"
      : status === "FAILED" || status === "CANCELLED"
        ? "bg-destructive/10 text-destructive"
        : ["PENDING_SUBMISSION", "RUNNING", "CANCELLING"].includes(status)
          ? "bg-primary/10 text-primary"
          : "bg-muted text-muted-foreground";

  const label =
    status === "CANCELLED"
      ? locale === "de" ? "ABGEBROCHEN" : "CANCELLED"
      : status;

  return (
    <span className={cn("inline-flex rounded-full px-2.5 py-1 text-xs font-semibold", tone)}>
      {label}
    </span>
  );
}

function RunIcon({ status }: { status: string }) {
  return status === "FAILED" || status === "CANCELLED" ? (
    <CircleAlert className="text-destructive" size={18} />
  ) : ["PENDING_SUBMISSION", "QUEUED", "RUNNING", "CANCELLING"].includes(status) ? (
    <LoaderCircle className="animate-spin text-primary" size={18} />
  ) : status === "SUCCEEDED" ? (
    <Activity className="text-emerald-600" size={18} />
  ) : (
    <Clock3 className="text-muted-foreground" size={18} />
  );
}

function compareRuns(
  left: PipelineRun,
  right: PipelineRun,
  sort: { field: SortField; direction: "asc" | "desc" },
) {
  const number = (run: PipelineRun) =>
    sort.field === "urls"
      ? run.urls_processed
      : sort.field === "pdfs"
        ? run.pdfs_parsed + run.pdfs_reused
        : sort.field === "pages"
          ? run.pages_sent_to_llm + run.pages_reused
          : sort.field === "duration"
            ? milliseconds(run.started_at, run.completed_at)
            : 0;

  const leftValue =
    sort.field === "created"
      ? new Date(left.created_at).getTime()
      : sort.field === "status"
        ? left.status
        : number(left);

  const rightValue =
    sort.field === "created"
      ? new Date(right.created_at).getTime()
      : sort.field === "status"
        ? right.status
        : number(right);

  const result =
    typeof leftValue === "string" && typeof rightValue === "string"
      ? leftValue.localeCompare(rightValue)
      : Number(leftValue) - Number(rightValue);

  return sort.direction === "asc" ? result : -result;
}

function milliseconds(start: string | null, end: string | null) {
  return start && end
    ? Math.max(0, new Date(end).getTime() - new Date(start).getTime())
    : 0;
}

function duration(start: string | null, end: string | null, active = false) {
  if (!start) return "—";
  const seconds = Math.round(
    ((end ? new Date(end) : active ? new Date() : new Date(start)).getTime() -
      new Date(start).getTime()) /
      1000,
  );
  if (seconds < 60) return `${Math.max(seconds, 0)}s`;
  return `${Math.floor(seconds / 60)}m ${seconds % 60}s`;
}

function title(value: string) {
  return value
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}
