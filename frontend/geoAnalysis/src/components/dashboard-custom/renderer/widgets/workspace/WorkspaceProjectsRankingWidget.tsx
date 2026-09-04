"use client";

import React, { useMemo } from "react";
import Link from "next/link";
import { ArrowDownRight, ArrowUpRight, Minus, Trophy } from "lucide-react";
import { WorkspaceContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function WorkspaceProjectsRankingWidget({ context }: { context: WorkspaceContextData }) {
  const { overview, locale } = context;
  const isDe = locale === "de";

  const rankedProjects = useMemo(() => {
    return [...overview.projects].sort((a, b) => {
      if (a.score === null && b.score === null) return a.project.name.localeCompare(b.project.name);
      if (a.score === null) return 1;
      if (b.score === null) return -1;
      return b.score - a.score;
    });
  }, [overview.projects]);

  return (
    <article className="h-full w-full overflow-hidden flex flex-col justify-between rounded-2xl border bg-card p-5 shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-amber-500/10 text-amber-600 dark:text-amber-400">
            <Trophy size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "GEO-Score Rangliste & Leaderboard" : "GEO Score Portfolio Leaderboard"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Ranking aller Projekte nach aktuellem GEO-Score und Trend"
                : "Ranking of all projects by current GEO score and delta"}
            </p>
          </div>
        </div>

        <span className="rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-muted-foreground">
          {rankedProjects.length} {isDe ? "Projekte" : "Projects"}
        </span>
      </div>

      {/* Leaderboard List */}
      <div className="flex-1 min-h-0 overflow-y-auto space-y-2 pr-1 my-2">
        {rankedProjects.length > 0 ? (
          rankedProjects.map((item, index) => {
            const rank = index + 1;
            const score = item.score;
            const delta = item.score_delta;

            // Score color classes
            const scoreColor =
              score === null
                ? "text-muted-foreground"
                : score >= 80
                  ? "text-emerald-600 dark:text-emerald-400"
                  : score >= 60
                    ? "text-sky-600 dark:text-sky-400"
                    : score >= 40
                      ? "text-amber-600 dark:text-amber-400"
                      : "text-rose-600 dark:text-rose-400";

            const barColor =
              score === null
                ? "bg-muted"
                : score >= 80
                  ? "bg-emerald-500"
                  : score >= 60
                    ? "bg-sky-500"
                    : score >= 40
                      ? "bg-amber-500"
                      : "bg-rose-500";

            return (
              <Link
                key={item.project.id}
                href={`/${locale}/projects/${item.project.id}/overview`}
                className="group flex items-center gap-3 rounded-xl border border-transparent p-2.5 transition-all hover:border-border hover:bg-muted/40 hover:shadow-xs"
              >
                {/* Rank Badge */}
                <div
                  className={cn(
                    "flex size-7 shrink-0 items-center justify-center rounded-lg text-xs font-black",
                    rank === 1
                      ? "bg-amber-500/15 text-amber-600 dark:text-amber-400"
                      : rank === 2
                        ? "bg-slate-400/15 text-slate-600 dark:text-slate-300"
                        : rank === 3
                          ? "bg-amber-700/15 text-amber-700 dark:text-amber-500"
                          : "bg-muted text-muted-foreground",
                  )}
                >
                  {rank}
                </div>

                {/* Project Info */}
                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between gap-2 mb-1">
                    <span className="truncate text-xs font-bold text-foreground group-hover:text-primary transition-colors">
                      {item.project.name}
                    </span>
                    <div className="flex items-center gap-2 shrink-0">
                      {/* Delta Indicator */}
                      {delta !== null && delta !== undefined ? (
                        <span
                          className={cn(
                            "flex items-center text-[10px] font-bold",
                            delta > 0
                              ? "text-emerald-600 dark:text-emerald-400"
                              : delta < 0
                                ? "text-rose-600 dark:text-rose-400"
                                : "text-muted-foreground",
                          )}
                        >
                          {delta > 0 ? (
                            <ArrowUpRight size={12} />
                          ) : delta < 0 ? (
                            <ArrowDownRight size={12} />
                          ) : (
                            <Minus size={10} />
                          )}
                          {delta > 0 ? `+${delta.toFixed(1)}` : delta.toFixed(1)}
                        </span>
                      ) : null}

                      {/* Score Value */}
                      <span className={cn("text-sm font-black font-mono", scoreColor)}>
                        {score !== null ? score.toFixed(1) : "—"}
                      </span>
                    </div>
                  </div>

                  {/* Progress Bar */}
                  <div className="h-1.5 w-full rounded-full bg-muted/70 overflow-hidden">
                    <div
                      className={cn("h-full rounded-full transition-all duration-300", barColor)}
                      style={{ width: `${score !== null ? Math.min(100, Math.max(0, score)) : 0}%` }}
                    />
                  </div>
                </div>
              </Link>
            );
          })
        ) : (
          <div className="flex h-28 items-center justify-center rounded-xl border border-dashed text-xs text-muted-foreground">
            {isDe ? "Keine Projekte im Workspace gefunden." : "No projects found in workspace."}
          </div>
        )}
      </div>
    </article>
  );
}
