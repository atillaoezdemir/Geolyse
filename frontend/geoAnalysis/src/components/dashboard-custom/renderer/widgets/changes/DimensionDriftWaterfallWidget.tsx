"use client";

import React from "react";
import Link from "next/link";
import { ArrowDownRight, ArrowUpRight, BarChart3, Minus } from "lucide-react";
import { ProjectChangesContextData } from "../../../types";
import { cn } from "@/lib/utils";
import { categoryScoreMap, getHistoricalComparison } from "./comparison";

export function DimensionDriftWaterfallWidget({ context }: { context: ProjectChangesContextData }) {
  const { history, projectId, locale, benchmarkMode = "previous" } = context;
  const isDe = locale === "de";
  const comparison = getHistoricalComparison(history, benchmarkMode);

  const dimensionDrifts = (() => {
    const currentScores = categoryScoreMap(comparison.current);
    const targetScores = categoryScoreMap(comparison.target);
    return (comparison.current?.categories ?? []).flatMap((criterion) => {
      const current = currentScores.get(criterion.code.toLowerCase());
      const previous = targetScores.get(criterion.code.toLowerCase());
      if (current === undefined || previous === undefined) return [];
      const delta = Math.round((current - previous) * 10) / 10;
      return {
        code: criterion.code,
        name: criterion.name || criterion.code,
        current,
        previous,
        delta,
      };
    });
  })();

  return (
    <div className="h-full w-full flex flex-col justify-between p-5 overflow-hidden rounded-2xl border bg-card shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 border-b border-border/50 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary">
            <BarChart3 size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Dimensionale Kriterien-Verschiebung" : "LLM Criteria Drift Breakdown"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Netto-Score-Delta aufgeschlüsselt nach den 6 Bewertungsdimensionen"
                : "Net score delta broken down across all 6 evaluation criteria"}
            </p>
          </div>
        </div>

        <Link
          href={`/${locale}/projects/${projectId}/geo-score`}
          className="rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-muted-foreground hover:bg-muted"
        >
          {isDe ? "Kriterien" : "Details"}
        </Link>
      </div>

      {/* Waterfall List */}
      <div className="flex-1 min-h-0 overflow-y-auto space-y-2.5 my-2 pr-1">
        {dimensionDrifts.length === 0 ? (
          <p className="flex h-full min-h-28 items-center justify-center rounded-xl border border-dashed bg-muted/10 p-4 text-center text-xs text-muted-foreground">
            {isDe ? "Für die ausgewählten Durchläufe liegen keine vergleichbaren Kriterienwerte vor." : "No comparable criterion values are available for the selected runs."}
          </p>
        ) : dimensionDrifts.map((item) => {
          const isPositive = item.delta > 0;
          const isNegative = item.delta < 0;

          return (
            <div key={item.code} className="rounded-xl border bg-muted/[0.03] p-2.5">
              <div className="flex items-center justify-between text-xs mb-1">
                <span className="font-bold text-foreground truncate max-w-[65%]">
                  {item.name}
                </span>
                <div className="flex items-center gap-2 shrink-0">
                  <span className="text-[11px] text-muted-foreground font-mono">
                    {item.previous.toFixed(1)} → {item.current.toFixed(1)}
                  </span>

                  <span
                    className={cn(
                      "flex items-center rounded-md px-1.5 py-0.5 text-[11px] font-bold font-mono",
                      isPositive
                        ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                        : isNegative
                          ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                          : "bg-muted text-muted-foreground",
                    )}
                  >
                    {isPositive ? (
                      <ArrowUpRight size={11} className="mr-0.5" />
                    ) : isNegative ? (
                      <ArrowDownRight size={11} className="mr-0.5" />
                    ) : (
                      <Minus size={10} className="mr-0.5" />
                    )}
                    {isPositive ? `+${item.delta.toFixed(1)}` : item.delta.toFixed(1)}
                  </span>
                </div>
              </div>

              {/* Progress bar visual */}
              <div className="h-1.5 w-full rounded-full bg-muted overflow-hidden">
                <div
                  className={cn(
                    "h-full rounded-full transition-all duration-300",
                    isPositive ? "bg-emerald-500" : isNegative ? "bg-rose-500" : "bg-muted-foreground/40",
                  )}
                  style={{ width: `${Math.min(100, Math.max(0, item.current))}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>

      {/* Footer Info */}
      <div className="flex items-center justify-between rounded-xl bg-muted/30 px-3 py-2 text-xs text-muted-foreground shrink-0">
        <span>{isDe ? "Vergleichsbasis:" : "Comparison baseline:"}</span>
        <span className="font-semibold text-foreground">
          {benchmarkMode === "previous"
            ? (isDe ? "Aktueller vs. vorheriger Pipeline-Lauf" : "Current vs previous pipeline run")
            : (isDe ? "Aktueller vs. erster Baseline-Lauf" : "Current vs initial baseline run")}
        </span>
      </div>
    </div>
  );
}
