"use client";

import React, { useMemo } from "react";
import Link from "next/link";
import { Activity, AlertCircle, CheckCircle2, Clock, Loader2 } from "lucide-react";
import { WorkspaceContextData } from "../../../types";

export function WorkspacePipelineMonitorWidget({ context }: { context: WorkspaceContextData }) {
  const { overview, locale } = context;
  const isDe = locale === "de";

  const activeAnalysesCount = overview.active_analyses;

  // Projects sorted so active or recently run projects appear first
  const sortedRuns = useMemo(() => {
    return [...overview.projects].sort((a, b) => {
      const aRunning = a.latest_run_status === "RUNNING" || a.latest_run_status === "QUEUED";
      const bRunning = b.latest_run_status === "RUNNING" || b.latest_run_status === "QUEUED";
      if (aRunning && !bRunning) return -1;
      if (!aRunning && bRunning) return 1;

      const aTime = a.latest_run_at ? new Date(a.latest_run_at).getTime() : 0;
      const bTime = b.latest_run_at ? new Date(b.latest_run_at).getTime() : 0;
      return bTime - aTime;
    });
  }, [overview.projects]);

  return (
    <article className="h-full w-full overflow-hidden flex flex-col justify-between rounded-2xl border bg-card p-5 shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-sky-500/10 text-sky-600 dark:text-sky-400">
            <Activity size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Pipeline & Analyse-Monitor" : "Pipeline & Analysis Monitor"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Echtzeit-Status der Trawl- & LLM-Verarbeitungsprozesse"
                : "Real-time status of crawl and LLM evaluation runs"}
            </p>
          </div>
        </div>

        {activeAnalysesCount > 0 ? (
          <span className="flex items-center gap-1.5 rounded-lg bg-sky-500/10 px-2.5 py-1 text-xs font-bold text-sky-600 dark:text-sky-400">
            <Loader2 size={12} className="animate-spin" />
            {activeAnalysesCount} {isDe ? "aktiv" : "running"}
          </span>
        ) : (
          <span className="flex items-center gap-1.5 rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-muted-foreground">
            <CheckCircle2 size={12} className="text-emerald-500" />
            {isDe ? "Bereit" : "Idle"}
          </span>
        )}
      </div>

      {/* Projects Pipeline List */}
      <div className="flex-1 min-h-0 overflow-y-auto space-y-2 pr-1 my-2">
        {sortedRuns.length > 0 ? (
          sortedRuns.map((item) => {
            const status = item.latest_run_status;
            const stage = item.latest_run_stage;
            const isRunning = status === "RUNNING" || status === "QUEUED";
            const isFailed = status === "FAILED" || status === "CRASHED";
            const isSucceeded = status === "COMPLETED" || status === "SUCCEEDED";

            const formattedDate = item.latest_run_at
              ? new Date(item.latest_run_at).toLocaleDateString(isDe ? "de-DE" : "en-US", {
                  month: "short",
                  day: "numeric",
                  hour: "2-digit",
                  minute: "2-digit",
                })
              : null;

            return (
              <Link
                key={item.project.id}
                href={`/${locale}/projects/${item.project.id}/overview`}
                className="group flex items-center justify-between gap-3 rounded-xl border border-muted/70 bg-muted/[0.04] p-3 transition-colors hover:border-primary/40 hover:bg-muted/30"
              >
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <span className="truncate text-xs font-bold text-foreground group-hover:text-primary transition-colors">
                      {item.project.name}
                    </span>
                    {stage ? (
                      <span className="rounded bg-muted px-1.5 py-0.5 text-[9px] font-mono font-semibold uppercase text-muted-foreground">
                        {stage}
                      </span>
                    ) : null}
                  </div>

                  <div className="mt-1 flex items-center gap-2 text-[11px] text-muted-foreground">
                    <Clock size={11} />
                    <span>{formattedDate ? formattedDate : isDe ? "Noch nicht analysiert" : "Not yet run"}</span>
                  </div>
                </div>

                {/* Status Badge */}
                <div className="shrink-0">
                  {isRunning ? (
                    <span className="flex items-center gap-1 rounded-md bg-sky-500/10 px-2 py-0.5 text-[11px] font-semibold text-sky-600 dark:text-sky-400">
                      <Loader2 size={11} className="animate-spin" />
                      {status}
                    </span>
                  ) : isFailed ? (
                    <span className="flex items-center gap-1 rounded-md bg-rose-500/10 px-2 py-0.5 text-[11px] font-semibold text-rose-600 dark:text-rose-400">
                      <AlertCircle size={11} />
                      {isDe ? "Fehlgeschlagen" : "Failed"}
                    </span>
                  ) : isSucceeded ? (
                    <span className="flex items-center gap-1 rounded-md bg-emerald-500/10 px-2 py-0.5 text-[11px] font-semibold text-emerald-600 dark:text-emerald-400">
                      <CheckCircle2 size={11} />
                      {isDe ? "Fertig" : "Done"}
                    </span>
                  ) : (
                    <span className="rounded-md border bg-muted/40 px-2 py-0.5 text-[10px] font-medium text-muted-foreground">
                      {isDe ? "Inaktiv" : "Inactive"}
                    </span>
                  )}
                </div>
              </Link>
            );
          })
        ) : (
          <div className="flex h-28 items-center justify-center rounded-xl border border-dashed text-xs text-muted-foreground">
            {isDe ? "Keine Pipeline-Aktivität vorhanden." : "No pipeline runs available."}
          </div>
        )}
      </div>
    </article>
  );
}
