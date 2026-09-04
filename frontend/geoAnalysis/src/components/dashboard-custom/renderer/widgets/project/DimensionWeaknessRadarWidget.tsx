"use client";

import React, { useMemo } from "react";
import Link from "next/link";
import { ArrowRight, Lightbulb, Target } from "lucide-react";
import { ProjectContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function DimensionWeaknessRadarWidget({ context }: { context: ProjectContextData }) {
  const { history, projectId, locale } = context;
  const isDe = locale === "de";

  // Find latest point categories
  const latestCategories = useMemo(() => {
    const points = (history?.points ?? []).filter((p) => p.overall_score !== null);
    if (points.length === 0) return [];
    const latest = points[points.length - 1];
    return latest.categories ?? [];
  }, [history?.points]);

  // Sort by lowest score first to pinpoint weaknesses
  const weakestDimensions = useMemo(() => {
    return [...latestCategories].sort((a, b) => a.score - b.score);
  }, [latestCategories]);

  return (
    <div className="h-full w-full flex flex-col justify-between p-5 overflow-hidden rounded-2xl border bg-card shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 border-b border-border/50 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-amber-500/10 text-amber-600 dark:text-amber-400">
            <Target size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Schwächste Kriterien & Potenziale" : "Weakest Criteria & Opportunities"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "LLM-Bewertungsdimensionen mit dem größten Hebel zur Verbesserung"
                : "LLM evaluation dimensions with highest score growth leverage"}
            </p>
          </div>
        </div>

        <Link
          href={`/${locale}/projects/${projectId}/geo-score`}
          className="inline-flex items-center gap-1 text-xs font-semibold text-primary hover:underline"
        >
          <span>{isDe ? "Kriterien" : "Details"}</span>
          <ArrowRight size={12} />
        </Link>
      </div>

      {/* Weakest dimensions list */}
      <div className="flex-1 min-h-0 overflow-y-auto space-y-3 my-2 pr-1">
        {weakestDimensions.length > 0 ? (
          weakestDimensions.slice(0, 3).map((dim, idx) => {
            const potentialGain = Math.max(0, 80 - dim.score);
            const scoreColor =
              dim.score >= 70
                ? "text-emerald-600"
                : dim.score >= 50
                  ? "text-amber-600"
                  : "text-rose-600";
            const barBg =
              dim.score >= 70
                ? "bg-emerald-500"
                : dim.score >= 50
                  ? "bg-amber-500"
                  : "bg-rose-500";

            return (
              <div key={dim.code || idx} className="rounded-xl border bg-muted/[0.04] p-3">
                <div className="flex items-center justify-between text-xs mb-1.5">
                  <span className="font-bold text-foreground truncate max-w-[65%]">
                    {dim.name || dim.code}
                  </span>
                  <div className="flex items-center gap-2 shrink-0">
                    {potentialGain > 0 ? (
                      <span className="flex items-center gap-0.5 text-[10px] font-semibold text-amber-600 dark:text-amber-400">
                        <Lightbulb size={11} />
                        +{Math.round(potentialGain)} {isDe ? "Punkte Potenzial" : "pts potential"}
                      </span>
                    ) : null}
                    <span className={cn("font-black font-mono text-xs", scoreColor)}>
                      {dim.score.toFixed(1)}
                    </span>
                  </div>
                </div>

                <div className="h-1.5 w-full rounded-full bg-muted overflow-hidden">
                  <div
                    className={cn("h-full rounded-full transition-all duration-300", barBg)}
                    style={{ width: `${Math.min(100, Math.max(0, dim.score))}%` }}
                  />
                </div>
              </div>
            );
          })
        ) : (
          <div className="flex h-28 items-center justify-center text-xs text-muted-foreground">
            {isDe
              ? "Keine dimensionalen Bewertungsdaten verfügbar."
              : "No criteria evaluation breakdown available yet."}
          </div>
        )}
      </div>

      {/* Footer tip */}
      <div className="rounded-xl bg-amber-500/[0.06] border border-amber-500/20 px-3 py-2 text-[11px] text-muted-foreground flex items-center gap-2">
        <Lightbulb size={13} className="text-amber-600 shrink-0" />
        <span className="truncate">
          {isDe
            ? "Fokussiere Optimierungen zuerst auf diese Dimensionen für maximalen Score-Zuwachs."
            : "Focus content improvements on these dimensions for maximum GEO score lift."}
        </span>
      </div>
    </div>
  );
}
