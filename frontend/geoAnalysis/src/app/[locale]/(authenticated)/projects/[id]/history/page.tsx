"use client";

import {
  Activity,
  ArrowUpDown,
  CheckCircle2,
  CircleAlert,
  Clock3,
  LoaderCircle,
  RefreshCw,
  SlidersHorizontal,
  Workflow,
} from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { useParams, useRouter } from "next/navigation";

import { listProjectPipelineRuns } from "@/api/pipelines";
import type { PipelineRun } from "@/api/types";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { useResource } from "@/hooks/use-resource";
import { cn } from "@/lib/utils";
import { isActivePipelineStatus } from "@/lib/pipeline-runs";

const ALL_COLUMNS = [
  "status",
  "urls",
  "pdfs",
  "pages",
  "duration",
  "started",
  "finished",
];

type SortField =
  | "created"
  | "status"
  | "urls"
  | "pdfs"
  | "pages"
  | "duration"
  | "started"
  | "finished";

export default function ProjectHistoryPage() {
  const { id, locale } = useParams<{ id: string; locale: string }>();
  const isDe = locale === "de";
  const router = useRouter();
  const loadRuns = useCallback(() => listProjectPipelineRuns(id), [id]);
  const runs = useResource<PipelineRun[]>(loadRuns, Boolean(id));
  const [columns, setColumns] = useState<string[]>(ALL_COLUMNS);
  const visible = new Set(columns);
  const [sort, setSort] = useState<{ field: SortField; direction: "asc" | "desc" }>({
    field: "created",
    direction: "desc",
  });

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

  if ((runs.isLoading && !runs.data) || (runs.error && !runs.data)) {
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
      <header className="rounded-3xl border bg-card p-6 shadow-sm md:p-7 flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="text-sm font-semibold text-primary">
            {isDe ? "Prozess-Historie" : "Project operations"}
          </p>
          <h1 className="mt-1 text-3xl font-semibold tracking-tight text-foreground">
            {isDe ? "Analyse-Verlauf" : "Analysis history"}
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">
            {isDe
              ? "Vergleichen Sie jede Analyse, deren verarbeitete Seiten und die benötigte Laufzeit."
              : "Compare every project analysis, its processing output and elapsed time."}
          </p>
        </div>

        {active > 0 && (
          <div className="inline-flex items-center gap-2 rounded-2xl border border-emerald-500/30 bg-emerald-500/10 px-3.5 py-1.5 text-xs font-semibold text-emerald-800 dark:text-emerald-300">
            <span className="relative flex size-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full size-2 bg-emerald-500"></span>
            </span>
            <span>{isDe ? "Live-Synchronisierung aktiv" : "Live auto-sync active"}</span>
          </div>
        )}
      </header>

      <section className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        <Kpi
          icon={Workflow}
          label={isDe ? "Gesamte Analysen" : "Total analyses"}
          value={data.length}
          detail={isDe ? "Protokollierte Durchläufe" : "Recorded pipeline runs"}
        />
        <Kpi
          icon={CheckCircle2}
          label={isDe ? "Erfolgreich" : "Succeeded"}
          value={successful}
          detail={isDe ? "Ohne Fehler abgeschlossen" : "Completed without a run failure"}
          tone="success"
        />
        <Kpi
          icon={LoaderCircle}
          label={isDe ? "Aktiv" : "Active"}
          value={active}
          detail={isDe ? "Wartend oder in Verarbeitung" : "Queued or currently processing"}
          tone={active > 0 ? "default" : "default"}
        />
        <Kpi
          icon={CircleAlert}
          label={isDe ? "Handlungsbedarf" : "Needs attention"}
          value={failed}
          detail={isDe ? "Fehlgeschlagen oder abgebrochen" : "Failed or cancelled runs"}
          tone={failed ? "danger" : "default"}
        />
      </section>

      <section className="overflow-hidden rounded-3xl border bg-card shadow-sm">
        <div className="flex flex-wrap items-end justify-between gap-3 border-b px-6 py-5">
          <div>
            <h2 className="text-lg font-semibold">
              {isDe ? "Analysedurchläufe" : "Analysis runs"}
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">
              {isDe
                ? "Klicken Sie auf eine Spaltenüberschrift, um die Tabelle zu sortieren."
                : "Select a column title to sort the run history."}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2.5">
            <button
              type="button"
              onClick={() => void runs.reload()}
              className="inline-flex items-center gap-1.5 rounded-xl border bg-background px-3 py-1.5 text-xs font-semibold text-muted-foreground transition hover:text-foreground cursor-pointer"
            >
              <RefreshCw size={12} className={runs.isLoading ? "animate-spin" : ""} />
              {isDe ? "Aktualisieren" : "Refresh"}
            </button>
            <ColumnMenu
              columns={columns}
              all={ALL_COLUMNS}
              isDe={isDe}
              onToggle={(column) =>
                setColumns((current) =>
                  current.includes(column) ? current.filter((c) => c !== column) : [...current, column],
                )
              }
            />
            <span className="text-sm text-muted-foreground ml-1">
              {data.length} {isDe ? "gesamt" : "total"}
            </span>
          </div>
        </div>

        {data.length ? (
          <div className="overflow-x-auto">
            <table className="min-w-[1050px] w-full text-left">
              <thead className="bg-muted/35 text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                <tr>
                  <Head label={isDe ? "Analyse" : "Analysis"} field="created" sort={sort} onSort={toggle} />
                  {visible.has("status") && <Head label="Status" field="status" sort={sort} onSort={toggle} />}
                  {visible.has("urls") && <Head label="URLs" field="urls" sort={sort} onSort={toggle} />}
                  {visible.has("pdfs") && <Head label="PDFs" field="pdfs" sort={sort} onSort={toggle} />}
                  {visible.has("pages") && <Head label={isDe ? "Seiten" : "Pages"} field="pages" sort={sort} onSort={toggle} />}
                  {visible.has("duration") && <Head label={isDe ? "Dauer" : "Duration"} field="duration" sort={sort} onSort={toggle} />}
                  {visible.has("started") && <Head label={isDe ? "Gestartet" : "Started"} field="started" sort={sort} onSort={toggle} />}
                  {visible.has("finished") && <Head label={isDe ? "Beendet" : "Finished"} field="finished" sort={sort} onSort={toggle} />}
                </tr>
              </thead>
              <tbody>
                {ordered.map((run) => {
                  const isActive = isActivePipelineStatus(run.status);
                  const isFormal = isFormalReportRun(run);

                  return (
                    <tr
                      key={run.id}
                      onClick={() => router.push(`/${locale}/projects/${id}/analysis/${run.id}`)}
                      className="border-t transition-colors hover:bg-muted/30 cursor-pointer"
                    >
                      <td className="px-6 py-4">
                        <div className="flex min-w-52 items-center gap-3">
                          <RunIcon status={run.status} />
                          <span>
                            <span className="block font-semibold group-hover:text-primary">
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
                        </div>
                      </td>
                      {visible.has("status") && (
                        <td className="px-4 py-4">
                          <Status status={run.status} locale={locale} />
                        </td>
                      )}
                      {visible.has("urls") && (
                        <td className="px-4 py-4">
                          {isFormal ? (
                            <span className="text-xs text-muted-foreground/60 font-mono">—</span>
                          ) : (
                            <ResultPair
                              primary={`${run.urls_processed}/${run.urls_discovered}`}
                              label={isDe ? "Verarbeitet / Entdeckt" : "Processed / discovered"}
                            />
                          )}
                        </td>
                      )}
                      {visible.has("pdfs") && (
                        <td className="px-4 py-4">
                          {isFormal ? (
                            <span className="text-xs text-muted-foreground/60 font-mono">—</span>
                          ) : (
                            <ResultPair
                              primary={String(run.pdfs_parsed)}
                              secondary={
                                run.pdfs_reused
                                  ? `${run.pdfs_reused} ${isDe ? "wiederverwendet" : "reused"}`
                                  : undefined
                              }
                              label={isDe ? "Neu geparst" : "Newly parsed"}
                            />
                          )}
                        </td>
                      )}
                      {visible.has("pages") && (
                        <td className="px-4 py-4">
                          {isFormal ? (
                            <span className="text-xs text-muted-foreground/60 font-mono">—</span>
                          ) : (
                            <ResultPair
                              primary={String(run.pages_sent_to_llm)}
                              secondary={
                                run.pages_reused
                                  ? `${run.pages_reused} ${isDe ? "wiederverwendet" : "reused"}`
                                  : undefined
                              }
                              label={isDe ? "Bewertet" : "Evaluated"}
                            />
                          )}
                        </td>
                      )}
                      {visible.has("duration") && (
                        <td className="px-4 py-4">
                          <span className="inline-flex items-center gap-1.5 text-sm font-semibold">
                            <Clock3 size={14} className="text-primary" />
                            {duration(run.started_at, run.completed_at, isActive)}
                          </span>
                        </td>
                      )}
                      {visible.has("started") && (
                        <td className="px-4 py-4 text-xs font-medium text-foreground whitespace-nowrap">
                          {formatTimestamp(run.started_at || run.created_at, locale)}
                        </td>
                      )}
                      {visible.has("finished") && (
                        <td className="px-4 py-4 text-xs font-medium text-muted-foreground whitespace-nowrap">
                          {run.completed_at ? (
                            <span className="text-foreground">{formatTimestamp(run.completed_at, locale)}</span>
                          ) : isActive ? (
                            <span className="inline-flex items-center gap-1 text-emerald-600 dark:text-emerald-400 font-semibold animate-pulse">
                              <LoaderCircle size={12} className="animate-spin" />
                              {isDe ? "Aktiv…" : "Running…"}
                            </span>
                          ) : (
                            "—"
                          )}
                        </td>
                      )}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="p-8 text-sm text-muted-foreground">
            {isDe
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
    sort.field === "created" || sort.field === "started"
      ? new Date(left.started_at || left.created_at).getTime()
      : sort.field === "finished"
        ? (left.completed_at ? new Date(left.completed_at).getTime() : 0)
        : sort.field === "status"
          ? left.status
          : number(left);

  const rightValue =
    sort.field === "created" || sort.field === "started"
      ? new Date(right.started_at || right.created_at).getTime()
      : sort.field === "finished"
        ? (right.completed_at ? new Date(right.completed_at).getTime() : 0)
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

function isFormalReportRun(run: PipelineRun): boolean {
  const p = (run.pipeline || "").toLowerCase();
  const s = (run.current_stage || "").toLowerCase();
  return p.includes("formal") || s.includes("formal");
}

function ColumnMenu({
  columns,
  all,
  isDe,
  onToggle,
}: {
  columns: string[];
  all: string[];
  isDe: boolean;
  onToggle: (column: string) => void;
}) {
  const columnLabels: Record<string, string> = isDe
    ? {
        status: "Status",
        urls: "URLs",
        pdfs: "PDFs",
        pages: "Seiten",
        duration: "Dauer",
        started: "Gestartet",
        finished: "Beendet",
      }
    : {
        status: "Status",
        urls: "URLs",
        pdfs: "PDFs",
        pages: "Pages",
        duration: "Duration",
        started: "Started",
        finished: "Finished",
      };

  const ref = useRef<HTMLDetailsElement>(null);
  useEffect(() => {
    const close = (event: MouseEvent) => {
      if (ref.current && !ref.current.contains(event.target as Node)) ref.current.open = false;
    };
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, []);

  return (
    <details ref={ref} className="relative">
      <summary className="flex cursor-pointer list-none items-center gap-1.5 rounded-xl border bg-background px-3 py-1.5 text-xs font-semibold text-muted-foreground hover:text-foreground transition select-none">
        <SlidersHorizontal size={13} />
        {isDe ? "Spalten" : "Columns"}
      </summary>
      <div className="absolute right-0 z-20 mt-2 w-48 rounded-xl border bg-popover p-2 shadow-xl">
        {all.map((column) => (
          <label
            key={column}
            className="flex items-center gap-2 rounded-lg px-2 py-1.5 text-xs font-medium hover:bg-muted cursor-pointer"
          >
            <input
              type="checkbox"
              checked={columns.includes(column)}
              onChange={() => onToggle(column)}
              className="rounded text-primary focus:ring-primary"
            />
            {columnLabels[column] || column}
          </label>
        ))}
      </div>
    </details>
  );
}
