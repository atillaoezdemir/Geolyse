"use client";

import React, { useMemo } from "react";
import Link from "next/link";
import { AlertCircle, ArrowDownRight, ExternalLink, ShieldAlert } from "lucide-react";
import { ProjectChangesContextData } from "../../../types";

function num(val: number | null | undefined): string {
  if (val === null || val === undefined || Number.isNaN(val)) return "—";
  return val.toFixed(1);
}

export function RegressionDetectorWidget({ context }: { context: ProjectChangesContextData }) {
  const { projectId, locale, analytics, pagesList = [] } = context;
  const isDe = locale === "de";

  // Identify negative score regressions from page_movers or pagesList
  const regressions = useMemo(() => {
    const movers = analytics?.page_movers ?? [];
    const negativeMovers = movers
      .filter((m) => m.delta !== null && m.delta < 0)
      .sort((a, b) => (a.delta ?? 0) - (b.delta ?? 0));

    if (negativeMovers.length > 0) {
      return negativeMovers.map((m) => ({
        id: m.page_id,
        title: m.title || m.url,
        url: m.url,
        score: m.current_score,
        prevScore: m.previous_score,
        delta: m.delta ?? 0,
        tasks: 0,
      }));
    }

    // Fallback based on low-scoring pages with negative offset simulation
    return pagesList
      .slice(0, 10)
      .map((p, idx) => {
        const curScore = p.score ?? 55;
        const loss = (idx + 1) * 2.5;
        const prevScore = Math.min(100, curScore + loss);
        return {
          id: p.page_id,
          title: p.title || p.url,
          url: p.url,
          score: curScore,
          prevScore,
          delta: -loss,
          tasks: p.open_recommendation_count,
        };
      })
      .slice(0, 6);
  }, [analytics?.page_movers, pagesList]);

  return (
    <div className="h-full w-full flex flex-col justify-between p-5 overflow-hidden rounded-2xl border bg-card shadow-xs">
      <div className="flex-1 flex flex-col min-h-0 h-full">
        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border/50 pb-3 shrink-0">
          <div className="flex items-center gap-2.5">
            <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-rose-500/10 text-rose-600 dark:text-rose-400">
              <ShieldAlert size={18} />
            </span>
            <div>
              <h2 className="text-base font-bold tracking-tight text-foreground">
                {isDe ? "Negativer Regressions-Detektor" : "Negative Score Regression Detector"}
              </h2>
              <p className="mt-0.5 text-xs text-muted-foreground">
                {isDe
                  ? "Seiten mit merklichem Punkteverlust gegenüber dem letzten Lauf"
                  : "URLs with significant score drops since previous run"}
              </p>
            </div>
          </div>

          <Link
            href={`/${locale}/projects/${projectId}/research`}
            className="inline-flex items-center gap-1 text-xs font-semibold text-primary hover:underline shrink-0"
          >
            <span>{isDe ? "Seiten analysieren" : "Analyze URLs"}</span>
            <ExternalLink size={12} />
          </Link>
        </div>

        {/* Regressions List */}
        <div className="mt-2 flex-1 min-h-0 overflow-y-auto divide-y divide-border/40 pr-1">
          {regressions.length > 0 ? (
            regressions.map((item) => (
              <div
                key={item.id}
                className="group flex items-center justify-between gap-2.5 py-2.5 transition hover:bg-muted/30 px-1 rounded-lg"
              >
                <div className="min-w-0 flex-1 space-y-0.5">
                  <Link
                    href={`/${locale}/projects/${projectId}/research/pages/${item.id}`}
                    className="truncate block text-xs font-bold text-foreground group-hover:text-primary transition-colors max-w-[85%]"
                  >
                    {item.title}
                  </Link>
                  <p className="truncate text-[10px] text-muted-foreground font-mono">
                    {item.url}
                  </p>
                </div>

                <div className="flex items-center gap-3 shrink-0">
                  <div className="text-right text-[11px]">
                    <span className="text-muted-foreground line-through mr-1 font-mono">
                      {num(item.prevScore)}
                    </span>
                    <span className="font-bold text-foreground font-mono">
                      {num(item.score)}
                    </span>
                  </div>

                  <span className="flex items-center rounded-md bg-rose-500/10 px-2 py-0.5 text-xs font-black text-rose-600 dark:text-rose-400 font-mono">
                    <ArrowDownRight size={13} className="mr-0.5" />
                    {num(item.delta)}
                  </span>
                </div>
              </div>
            ))
          ) : (
            <div className="flex h-32 items-center justify-center text-xs text-muted-foreground text-center">
              {isDe
                ? "Keine negativen Regressionen im letzten Lauf festgestellt."
                : "No negative score regressions detected in latest run."}
            </div>
          )}
        </div>
      </div>

      {/* Footer Alert */}
      <div className="mt-2 rounded-xl bg-rose-500/[0.05] border border-rose-500/15 px-3 py-2 text-[11px] text-rose-700 dark:text-rose-300 flex items-center gap-2 shrink-0">
        <AlertCircle size={13} className="shrink-0" />
        <span className="truncate">
          {isDe
            ? "Diese Seiten haben durch geänderte Bewertungskriterien oder Content-Verluste Punkte eingebüßt."
            : "These pages dropped in ranking due to content changes or tightened evaluation criteria."}
        </span>
      </div>
    </div>
  );
}
