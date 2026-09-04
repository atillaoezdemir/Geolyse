"use client";

import React from "react";
import Link from "next/link";
import {
  AlertCircle,
  ArrowRight,
  ExternalLink,
  LoaderCircle,
  Play,
  RotateCw,
} from "lucide-react";
import { BenchmarkContextData } from "../../../types";
import type { BenchmarkLeaderboardItem } from "@/api/types";
import { cn } from "@/lib/utils";

const PALETTE = [
  { stroke: "#10b981", border: "border-emerald-500", text: "text-emerald-600 dark:text-emerald-400", bg: "bg-emerald-500/10" },
  { stroke: "#3b82f6", border: "border-blue-500", text: "text-blue-600 dark:text-blue-400", bg: "bg-blue-500/10" },
  { stroke: "#f59e0b", border: "border-amber-500", text: "text-amber-600 dark:text-amber-400", bg: "bg-amber-500/10" },
  { stroke: "#8b5cf6", border: "border-purple-500", text: "text-purple-600 dark:text-purple-400", bg: "bg-purple-500/10" },
];

export function BenchmarkLeaderboardWidget({ context }: { context: BenchmarkContextData }) {
  const {
    analytics,
    locale,
    startingProjectId,
    onTriggerSingle,
  } = context;

  const isDe = locale === "de";
  const leaderboard: BenchmarkLeaderboardItem[] = analytics.leaderboard || [];

  return (
    <section className="space-y-4 h-full">

      <div className="grid h-full gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {leaderboard.map((item: BenchmarkLeaderboardItem, idx: number) => {
          const color = PALETTE[idx % PALETTE.length];
          const rankLabel = isDe
            ? idx === 0 ? "🥇 Rang 1" : idx === 1 ? "🥈 Rang 2" : "🥉 Rang 3"
            : idx === 0 ? "🥇 Rank 1" : idx === 1 ? "🥈 Rank 2" : "🥉 Rank 3";
          const isRunning = item.status === "running" || item.status === "queued";
          const isUnanalyzed = item.status === "not_analyzed" || (item.overall_score === 0 && item.total_pages === 0);
          const isFailed = item.status === "failed";

          return (
            <article
              key={item.project_id}
              className={cn(
                "relative h-full rounded-2xl border bg-card p-4 shadow-xs space-y-3 overflow-hidden transition hover:shadow-md flex flex-col justify-between",
                idx === 0 && item.overall_score > 0 && "border-amber-500/40 ring-1 ring-amber-500/20",
                item.role === "primary" && "bg-gradient-to-b from-primary/[0.03] to-card",
              )}
            >
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-3">
                  <div className="space-y-1 min-w-0">
                    <span className="rounded-md bg-muted px-2 py-0.5 text-[10px] font-bold text-muted-foreground uppercase">
                      {item.overall_score > 0 ? rankLabel : isDe ? "Bereit" : "Ready"}
                    </span>
                    <h3 className="text-sm font-bold text-foreground truncate" title={item.name}>{item.name}</h3>
                    <a
                      href={item.website_url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-xs text-muted-foreground hover:text-foreground font-mono flex items-center gap-1 truncate"
                    >
                      <span className="truncate">{item.domain}</span>
                      <ExternalLink size={11} className="shrink-0" />
                    </a>
                  </div>

                  <div className="flex flex-col items-end gap-1.5 shrink-0">
                    {item.role === "primary" ? (
                      <span className="rounded-lg bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border border-emerald-500/30 px-2 py-1 text-[11px] font-bold">
                        ⭐ {isDe ? "Hauptinstitution" : "Primary"}
                      </span>
                    ) : (
                      <span className="rounded-lg bg-muted text-muted-foreground border px-2 py-1 text-[11px] font-medium">
                        {isDe ? "Mitbewerber" : "Competitor"}
                      </span>
                    )}

                  </div>
                </div>

                <div className="flex items-baseline justify-between border-y py-2">
                  <div>
                    <span className="text-2xl font-extrabold tracking-tight text-foreground">
                      {item.overall_score}
                    </span>
                    <span className="text-sm font-semibold text-muted-foreground"> / 100</span>
                  </div>

                  <span className="text-[11px] text-muted-foreground font-medium">{item.total_pages} {isDe ? "Seiten" : "Pages"}</span>
                </div>

                <div className="space-y-1.5">
                  <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{
                        width: `${item.overall_score}%`,
                        backgroundColor: color.stroke,
                      }}
                    />
                  </div>
                </div>

                {isRunning ? (
                  <div className="flex items-center justify-between rounded-xl bg-blue-500/10 border border-blue-500/30 p-2 text-xs">
                    <div className="flex items-center gap-2 text-blue-700 dark:text-blue-300 font-semibold">
                      <LoaderCircle size={14} className="animate-spin text-blue-600" />
                      <span>{isDe ? "Wird analysiert…" : "Analyzing…"}</span>
                    </div>
                  </div>
                ) : isFailed ? (
                  <div className="flex items-center justify-between rounded-xl bg-destructive/10 border border-destructive/30 p-2 text-xs">
                    <span className="text-[11px] font-semibold text-destructive flex items-center gap-1">
                      <AlertCircle size={13} />
                      <span>{isDe ? "Fehlgeschlagen" : "Failed"}</span>
                    </span>
                    {onTriggerSingle && (
                      <button
                        type="button"
                        disabled={startingProjectId === item.project_id}
                        onClick={() => onTriggerSingle(item.project_id)}
                        className="inline-flex items-center gap-1 rounded-lg bg-destructive text-destructive-foreground px-2.5 py-1 text-xs font-semibold hover:opacity-90 disabled:opacity-50 cursor-pointer shadow-xs"
                      >
                        <RotateCw size={11} />
                        <span>{isDe ? "Wiederholen" : "Retry"}</span>
                      </button>
                    )}
                  </div>
                ) : isUnanalyzed ? (
                  <div className="flex items-center justify-between rounded-xl bg-muted/40 border border-border p-2 text-xs">
                    <span className="text-[11px] font-medium text-muted-foreground flex items-center gap-1">
                      <AlertCircle size={12} className="text-amber-500 shrink-0" />
                      <span>{isDe ? "Noch nicht analysiert" : "Not yet analyzed"}</span>
                    </span>
                    {onTriggerSingle && (
                      <button
                        type="button"
                        disabled={startingProjectId === item.project_id}
                        onClick={() => onTriggerSingle(item.project_id)}
                        className="inline-flex items-center gap-1.5 rounded-lg bg-primary px-3 py-1 text-xs font-semibold text-primary-foreground hover:opacity-90 disabled:opacity-50 cursor-pointer shadow-xs"
                      >
                        {startingProjectId === item.project_id ? (
                          <LoaderCircle size={12} className="animate-spin" />
                        ) : (
                          <Play size={11} className="fill-current" />
                        )}
                        <span>{isDe ? "Analyse starten" : "Start Analysis"}</span>
                      </button>
                    )}
                  </div>
                ) : null}
              </div>

              <div className="pt-2 border-t mt-2 flex items-center justify-end text-xs font-semibold">
                <Link
                  href={`/${locale}/projects/${item.project_id}/overview`}
                  className="inline-flex items-center gap-1 text-primary hover:underline"
                >
                  <span>{isDe ? "Projekt öffnen" : "Open Project"}</span>
                  <ArrowRight size={13} />
                </Link>
              </div>
            </article>
          );
        })}
      </div>
    </section>
  );
}
