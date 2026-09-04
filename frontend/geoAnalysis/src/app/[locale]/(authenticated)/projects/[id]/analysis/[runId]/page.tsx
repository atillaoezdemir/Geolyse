"use client";

import { useCallback, useEffect, useState } from "react";
import {
  CheckCircle2,
  CircleAlert,
  Clock3,
  FileCheck2,
  Files,
  LoaderCircle,
  Route,
  Square,
  Timer,
  Workflow,
} from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useTranslations } from "next-intl";

import { cancelPipelineRun, getPipelineRun, retryPipelineRun } from "@/api/pipelines";
import { ApiError } from "@/api/client";
import type { PipelineRun, PipelineRunStage } from "@/api/types";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { cn } from "@/lib/utils";
import {
  canCancelPipelineStatus,
  canRetryPipelineRun,
  isTerminalPipelineStatus,
  retryWaitSeconds,
} from "@/lib/pipeline-runs";

export default function AnalysisProgressPage() {
  const { id, runId, locale } = useParams<{ id: string; runId: string; locale: string }>();
  const router = useRouter();
  const t = useTranslations("pipelineRuns");
  const [run, setRun] = useState<PipelineRun | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [cancelling, setCancelling] = useState(false);
  const [retrying, setRetrying] = useState(false);
  const [showConfirmModal, setShowConfirmModal] = useState(false);

  const load = useCallback(async () => {
    try {
      setError(null);
      setRun(await getPipelineRun(runId));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Analysis status could not be loaded.");
    } finally {
      setLoading(false);
    }
  }, [runId]);

  useEffect(() => {
    void load();
  }, [load]);

  useEffect(() => {
    if (!run || isTerminalPipelineStatus(run.status)) return;
    const timer = window.setInterval(() => void load(), 3000);
    return () => window.clearInterval(timer);
  }, [load, run]);

  const executeCancel = async () => {
    try {
      setCancelling(true);
      setActionError(null);
      const updated = await cancelPipelineRun(runId);
      setRun((current) => current ? { ...current, status: updated.status } : current);
      setShowConfirmModal(false);
    } catch (err) {
      setActionError(err instanceof Error ? err.message : "Failed to cancel analysis");
    } finally {
      setCancelling(false);
    }
  };

  const executeRetry = async () => {
    try {
      setRetrying(true);
      setActionError(null);
      const retried = await retryPipelineRun(runId);
      router.push(`/${locale}/projects/${id}/analysis/${retried.id}`);
    } catch (reason) {
      if (reason instanceof ApiError && reason.status === 429) {
        setActionError(t("retry_wait", { seconds: reason.retryAfterSeconds ?? 1 }));
      } else {
        setActionError(reason instanceof Error ? reason.message : t("retry_failed"));
      }
    } finally {
      setRetrying(false);
    }
  };

  if (loading || error || !run) {
    return <ResourceState loading={loading} error={error} onRetry={load} />;
  }

  const completed = isTerminalPipelineStatus(run.status);
  const retryDelay = retryWaitSeconds(run);

  return (
    <div className="w-full space-y-5 pb-8">
      <ConfirmDialog
        isOpen={showConfirmModal}
        onClose={() => setShowConfirmModal(false)}
        onConfirm={executeCancel}
        isLoading={cancelling}
        title={locale === "de" ? "Analyse stoppen?" : "Stop analysis?"}
        description={
          locale === "de"
            ? "Möchten Sie diesen Analysedurchlauf wirklich abbrechen? Bereits verarbeitete Seiten bleiben gespeichert."
            : "Are you sure you want to stop this analysis run? Any pages already evaluated will remain saved."
        }
        confirmLabel={locale === "de" ? "Analyse stoppen" : "Stop analysis"}
        cancelLabel={locale === "de" ? "Abbrechen" : "Cancel"}
        tone="danger"
      />

      <header className="rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <div className="flex flex-wrap items-start justify-between gap-5">
          <div>
            <p className="text-sm font-semibold text-primary">
              {locale === "de" ? "GEOlyse Analyse" : "GEOlyse analysis"}
            </p>
            <h1 className="mt-2 text-3xl font-semibold tracking-tight">
              {run.status === "SUCCEEDED"
                ? locale === "de" ? "Analyse abgeschlossen" : "Analysis complete"
                : run.status === "CANCELLED"
                  ? locale === "de" ? "Analyse abgebrochen" : "Analysis cancelled"
                  : run.status === "FAILED"
                    ? locale === "de" ? "Handlungsbedarf" : "Analysis needs attention"
                    : locale === "de" ? "Analyse läuft…" : "Analysis in progress"}
            </h1>
            <p className="mt-2 text-sm text-muted-foreground">
              {run.status === "CANCELLED"
                ? t("cancelled_summary")
                : locale === "de"
                ? "Diese Ansicht aktualisiert sich automatisch, während die Analyse läuft."
                : "The workspace refreshes automatically while this analysis is running."}
            </p>
          </div>
          <div className="flex items-center gap-3">
            {canCancelPipelineStatus(run.status) && (
              <button
                type="button"
                disabled={cancelling}
                onClick={() => setShowConfirmModal(true)}
                className="inline-flex items-center gap-2 rounded-xl border border-destructive/40 bg-destructive/10 px-4 py-2 text-sm font-semibold text-destructive hover:bg-destructive hover:text-destructive-foreground transition cursor-pointer disabled:opacity-50"
              >
                <Square size={13} className="fill-current" />
                {cancelling
                  ? (locale === "de" ? "Wird abgebrochen…" : "Stopping…")
                  : (locale === "de" ? "Analyse stoppen" : "Stop analysis")}
              </button>
            )}
            {run.status === "CANCELLING" ? (
              <span className="text-sm font-medium text-muted-foreground">{t("cancellation_pending")}</span>
            ) : null}
            <RunBadge status={run.status} locale={locale} />
          </div>
        </div>

        <div className="mt-7 grid gap-3 sm:grid-cols-2 xl:grid-cols-6">
          <Metric icon={Route} label={locale === "de" ? "Entdeckte URLs" : "URLs discovered"} value={run.urls_discovered} />
          <Metric icon={FileCheck2} label={locale === "de" ? "Verarbeitete URLs" : "URLs processed"} value={run.urls_processed} />
          <Metric icon={Files} label={locale === "de" ? "Neu geparste PDFs" : "PDFs newly parsed"} value={run.pdfs_parsed} />
          <Metric icon={Files} label={locale === "de" ? "PDFs wiederverwendet" : "PDFs reused"} value={run.pdfs_reused} highlight={run.pdfs_reused > 0} />
          <Metric icon={Workflow} label={locale === "de" ? "Bewertete Seiten" : "Pages evaluated"} value={run.pages_sent_to_llm} />
          <Metric icon={Workflow} label={locale === "de" ? "Ergebnisse wiederverwendet" : "Page results reused"} value={run.pages_reused} highlight={run.pages_reused > 0} />
        </div>

        {run.error_message ? (
          <p className="mt-5 rounded-xl border border-destructive/30 bg-destructive/5 p-4 text-sm text-destructive">
            {run.error_message}
          </p>
        ) : null}
      </header>

      {actionError ? (
        <p role="alert" className="rounded-xl border border-destructive/30 bg-destructive/5 p-4 text-sm text-destructive">
          {actionError}
        </p>
      ) : null}

      <section className="grid gap-3 rounded-2xl border bg-card p-4 text-sm sm:grid-cols-3">
        <div><span className="text-muted-foreground">{t("attempt")}</span><p className="font-semibold">{run.attempt_number} / 3</p></div>
        <div><span className="text-muted-foreground">{t("last_orchestrator_state")}</span><p className="font-semibold">{run.last_prefect_state || "—"}</p></div>
        <div><span className="text-muted-foreground">{t("last_heartbeat")}</span><p className="font-semibold">{formatTimestamp(run.heartbeat_at)}</p></div>
      </section>

      <section className="overflow-hidden rounded-3xl border bg-card shadow-sm">
        <div className="flex flex-wrap items-end justify-between gap-4 border-b px-6 py-5 md:px-7">
          <div>
            <h2 className="text-lg font-semibold">
              {locale === "de" ? "Pipeline-Ablaufphasen" : "Pipeline stages"}
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">
              {locale === "de"
                ? "Jede Phase protokolliert ihre Laufzeit und Ergebnisse separat."
                : "Every stage reports its own elapsed time and persisted output metrics."}
            </p>
          </div>
          <div className="text-right text-xs text-muted-foreground">
            <p>{locale === "de" ? "Gestartet" : "Started"} {formatTimestamp(run.started_at)}</p>
            <p className="mt-1 font-medium text-foreground">
              {locale === "de" ? "Gesamtdauer" : "Total duration"} {duration(run.started_at, run.completed_at, !completed)}
            </p>
          </div>
        </div>
        <div className="overflow-x-auto">
          <ol className="min-w-[980px] divide-y">
            {run.stages.map((stage, index) => (
              <StageRow
                key={stage.id}
                stage={stage}
                index={index}
                runStatus={run.status}
                runCompletedAt={run.completed_at}
                running={!completed}
                labels={{
                  succeeded: t("stage_completed"),
                  running: t("stage_running"),
                  skipped: t("stage_skipped"),
                  failed: t("stage_failed"),
                  cancelled: t("stage_cancelled"),
                  waiting: t("stage_waiting"),
                  endedWithRun: (time) => t("stage_ended_with_run", { time }),
                }}
              />
            ))}
          </ol>
        </div>
        {!run.stages.length ? (
          <p className="m-6 rounded-2xl border border-dashed bg-muted/20 p-5 text-sm text-muted-foreground">
            {locale === "de"
              ? "Der Worker hat noch keine erste Phase gemeldet."
              : "The worker has not reported the first stage yet."}
          </p>
        ) : null}
      </section>

      {completed ? (
        <div className="flex flex-wrap justify-end gap-3">
          {canRetryPipelineRun(run) ? (
            <button
              type="button"
              disabled={retrying || retryDelay > 0}
              onClick={() => void executeRetry()}
              className="rounded-xl border border-primary/30 bg-primary/5 px-4 py-3 text-sm font-semibold text-primary disabled:opacity-50"
            >
              {retrying ? t("retrying") : retryDelay > 0 ? t("retry_in", { seconds: retryDelay }) : t("retry")}
            </button>
          ) : null}
          <Link
            className="rounded-xl border px-4 py-3 text-sm font-medium hover:bg-muted"
            href={`/${locale}/projects/${id}/overview`}
          >
            {locale === "de" ? "Projektübersicht" : "Project overview"}
          </Link>
          <Link
            className="rounded-xl bg-primary px-4 py-3 text-sm font-semibold text-primary-foreground"
            href={`/${locale}/projects/${id}/research`}
          >
            {locale === "de" ? "Recherche öffnen" : "Open research"}
          </Link>
        </div>
      ) : null}
    </div>
  );
}

type StageLabels = {
  succeeded: string;
  running: string;
  skipped: string;
  failed: string;
  cancelled: string;
  waiting: string;
  endedWithRun: (time: string) => string;
};

function StageRow({
  stage,
  index,
  runStatus,
  runCompletedAt,
  running,
  labels,
}: {
  stage: PipelineRunStage;
  index: number;
  runStatus: PipelineRun["status"];
  runCompletedAt: string | null;
  running: boolean;
  labels: StageLabels;
}) {
  const displayStatus = terminalStageStatus(stage.status, runStatus);
  const endedWithRun = displayStatus !== stage.status;
  const displayCompletedAt = stage.completed_at ?? (endedWithRun ? runCompletedAt : null);
  const metrics = stageMetrics(stage);
  const reused =
    numberMetric(stage.metrics, "reused_snapshot_pdf_count") + numberMetric(stage.metrics, "reused_count");

  return (
    <li className="grid grid-cols-[2.2rem_minmax(12rem,1.4fr)_9rem_12rem_minmax(20rem,1.2fr)] gap-4 px-6 py-5 md:px-7">
      <div className="pt-0.5"><StatusIcon status={displayStatus} /></div>
      <div>
        <p className="font-semibold capitalize">{index + 1}. {stage.name.replaceAll("_", " ")}</p>
        <p className="mt-1 text-xs text-muted-foreground">
          {stage.failure_reason || stageLabel(displayStatus, labels)}
        </p>
      </div>
      <div>
        <p className="text-[11px] font-semibold uppercase tracking-wide text-muted-foreground">Duration</p>
        <p className="mt-1 inline-flex items-center gap-1 text-sm font-semibold">
          <Timer size={14} className="text-primary" />
          {duration(stage.started_at, displayCompletedAt, running && displayStatus === "RUNNING")}
        </p>
      </div>
      <div>
        <p className="text-[11px] font-semibold uppercase tracking-wide text-muted-foreground">Time window</p>
        <p className="mt-1 text-xs font-medium">{formatTimestamp(stage.started_at)}</p>
        <p className="mt-1 text-xs text-muted-foreground">
          {endedWithRun && displayCompletedAt
            ? labels.endedWithRun(formatTimestamp(displayCompletedAt))
            : stage.completed_at ? `Finished ${formatTimestamp(stage.completed_at)}` : "Not finished"}
        </p>
      </div>
      <div className="flex flex-wrap content-start gap-2">
        {metrics.map(([label, value]) => <span key={label} className="rounded-lg bg-muted px-2.5 py-1.5 text-xs"><span className="text-muted-foreground">{label}</span> <strong className="ml-1">{value}</strong></span>)}
        {reused ? <span className="rounded-lg bg-emerald-500/10 px-2.5 py-1.5 text-xs font-semibold text-emerald-700 dark:text-emerald-300">{reused} reused</span> : null}
        {stage.error_count ? <span className="rounded-lg bg-destructive/10 px-2.5 py-1.5 text-xs font-semibold text-destructive">{stage.error_count} errors</span> : null}
        <span className={cn("rounded-lg px-2.5 py-1.5 text-xs font-semibold", statusTone(displayStatus))}>{displayStatus}</span>
      </div>
    </li>
  );
}

function stageMetrics(stage: PipelineRunStage) { const pairs: Array<[string, string]> = []; const add = (key: string, label: string) => { const value = numberMetric(stage.metrics, key); if (value) pairs.push([label, String(value)]); }; if (stage.name === "pdf_processing") { add("discovered_pdf_count", "discovered"); add("newly_parsed_pdf_count", "new"); add("failed_pdf_count", "failed"); add("skipped_pdf_count", "skipped"); } else if (stage.name === "llm_evaluation") { add("selected_page_count", "selected"); add("completed_page_count", "completed"); add("partial_page_count", "partial"); } else if (stage.name === "page_content_aggregation") { add("page_count", "pages"); add("completed_page_count", "completed"); add("waiting_page_count", "waiting"); } else if (stage.name === "project_content_aggregation") { add("page_count", "source pages"); } else { add("discovered_url_count", "discovered"); add("processed_url_count", "processed"); } return pairs; }
function numberMetric(metrics: Record<string, unknown>, key: string) { const value = metrics[key]; return typeof value === "number" ? value : Number(value || 0); }
function duration(start: string | null, end: string | null, active = false) { if (!start) return "Not started"; const seconds = Math.max(0, Math.round(((end ? new Date(end) : active ? new Date() : new Date(start)).getTime() - new Date(start).getTime()) / 1000)); if (seconds < 60) return `${seconds}s`; const minutes = Math.floor(seconds / 60); const remainder = seconds % 60; return `${minutes}m ${remainder}s`; }
function terminalStageStatus(
  stageStatus: PipelineRunStage["status"],
  runStatus: PipelineRun["status"],
): PipelineRunStage["status"] {
  return stageStatus === "RUNNING" && isTerminalPipelineStatus(runStatus) ? runStatus : stageStatus;
}
function stageLabel(status: PipelineRunStage["status"], labels: StageLabels) { return status === "SUCCEEDED" ? labels.succeeded : status === "RUNNING" ? labels.running : status === "SKIPPED" ? labels.skipped : status === "FAILED" ? labels.failed : status === "CANCELLED" ? labels.cancelled : labels.waiting; }
function Metric({ icon: Icon, label, value, highlight = false }: { icon: typeof Route; label: string; value: number; highlight?: boolean }) { return <div className={cn("rounded-2xl border bg-muted/45 p-4", highlight && "border-emerald-500/30 bg-emerald-500/5")}><Icon size={16} className={highlight ? "text-emerald-600" : "text-primary"} /><p className="mt-3 text-xs text-muted-foreground">{label}</p><p className="mt-1 text-2xl font-semibold">{value}</p></div>; }
function RunBadge({ status, locale = "en" }: { status: string; locale?: string }) {
  const failed = status === "FAILED" || status === "CANCELLED";
  const label =
    status === "CANCELLED"
      ? locale === "de"
        ? "ABGEBROCHEN"
        : "CANCELLED"
      : status === "PENDING_SUBMISSION"
        ? locale === "de" ? "WIRD ÜBERMITTELT" : "SUBMITTING"
      : status === "CANCELLING"
        ? locale === "de" ? "WIRD ABGEBROCHEN" : "CANCELLING"
      : status === "SUCCEEDED"
        ? locale === "de"
          ? "ERFOLGREICH"
          : "SUCCEEDED"
        : status;

  return (
    <span
      className={cn(
        "inline-flex items-center gap-2 rounded-full px-3 py-2 text-sm font-medium",
        failed
          ? "bg-destructive/10 text-destructive"
          : status === "SUCCEEDED"
            ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-300"
            : "bg-primary/10 text-primary",
      )}
    >
      {status === "SUCCEEDED" ? (
        <CheckCircle2 size={16} />
      ) : failed ? (
        <CircleAlert size={16} />
      ) : (
        <LoaderCircle className="animate-spin" size={16} />
      )}
      {label}
    </span>
  );
}
function StatusIcon({ status }: { status: string }) { return status === "SUCCEEDED" ? <CheckCircle2 className="text-emerald-600" size={20} /> : ["FAILED", "CANCELLED"].includes(status) ? <CircleAlert className="text-destructive" size={20} /> : ["PENDING_SUBMISSION", "RUNNING", "CANCELLING"].includes(status) ? <LoaderCircle className="animate-spin text-primary" size={20} /> : status === "SKIPPED" ? <Route className="text-muted-foreground" size={20} /> : <Clock3 className="text-muted-foreground" size={20} />; }
function statusTone(status: string) { return status === "SUCCEEDED" ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-300" : ["FAILED", "CANCELLED"].includes(status) ? "bg-destructive/10 text-destructive" : status === "RUNNING" ? "bg-primary/10 text-primary" : "bg-muted text-muted-foreground"; }
