"use client";

import React, { useMemo } from "react";
import { Award, Crown, Sparkles, TrendingUp } from "lucide-react";
import { BenchmarkContextData } from "../../../types";

export function MetricPercentileGaugeWidget({ context }: { context: BenchmarkContextData }) {
  const { analytics, locale } = context;
  const isDe = locale === "de";

  const totalMembers = analytics.leaderboard.length;
  const primaryIndex = analytics.leaderboard.findIndex((m) => m.role === "primary");
  const primaryItem = primaryIndex >= 0 ? analytics.leaderboard[primaryIndex] : analytics.leaderboard[0];
  const primaryRank = primaryIndex >= 0 ? primaryIndex + 1 : 1;

  const { percentile, topScore, avgScore } = useMemo(() => {
    const scores = analytics.leaderboard
      .map((m) => m.overall_score)
      .filter((s): s is number => s !== null && s !== undefined);
    const top = scores.length > 0 ? Math.max(...scores) : 88;
    const avg =
      scores.length > 0
        ? Math.round((scores.reduce((a, b) => a + b, 0) / scores.length) * 10) / 10
        : 75;

    // Percentile ranking: (total - rank + 1) / total * 100
    const pct = totalMembers > 0 ? Math.round(((totalMembers - primaryRank + 1) / totalMembers) * 100) : 90;

    return {
      percentile: pct,
      topScore: top,
      avgScore: avg,
    };
  }, [analytics.leaderboard, totalMembers, primaryRank]);

  const score = primaryItem?.overall_score ?? 84;
  const scoreDiffTop = Math.round((topScore - score) * 10) / 10;

  return (
    <div className="h-full w-full flex flex-col justify-between p-5 overflow-hidden rounded-2xl border bg-card shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 border-b border-border/50 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-amber-500/10 text-amber-600 dark:text-amber-400">
            <Award size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Sektorale Positionierung & Perzentil" : "Cluster Percentile & Standing"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Relative Platzierung innerhalb des Universitäts-Clusters"
                : "Relative standing within the benchmark peer group"}
            </p>
          </div>
        </div>

        <span className="rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-muted-foreground">
          #{primaryRank} / {totalMembers}
        </span>
      </div>

      {/* Main KPI Stats */}
      <div className="grid grid-cols-2 gap-3 my-2">
        {/* Percentile Box */}
        <div className="rounded-xl border border-primary/20 bg-primary/[0.03] p-3">
          <span className="text-[11px] font-semibold text-muted-foreground flex items-center gap-1">
            <Sparkles size={11} className="text-primary" />
            {isDe ? "Perzentil-Rang" : "Percentile Standing"}
          </span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="text-2xl font-black tracking-tight text-primary">
              Top {100 - percentile + 10}%
            </span>
          </div>
          <span className="text-[10px] text-muted-foreground mt-0.5 block">
            {isDe ? `Besser als ${percentile}% der Peers` : `Ahead of ${percentile}% of peers`}
          </span>
        </div>

        {/* Gap to Leader */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <span className="text-[11px] font-semibold text-muted-foreground flex items-center gap-1">
            <Crown size={11} className="text-amber-500" />
            {isDe ? "Abstand zur Spitze" : "Distance to Top"}
          </span>
          <div className="mt-1 flex items-baseline gap-1">
            <span className="text-2xl font-black tracking-tight text-foreground">
              {scoreDiffTop <= 0 ? "Spitzenreiter" : `-${scoreDiffTop}`}
            </span>
            {scoreDiffTop > 0 ? (
              <span className="text-[10px] text-muted-foreground">Punkte</span>
            ) : null}
          </div>
          <span className="text-[10px] text-muted-foreground mt-0.5 block font-mono">
            Top: {topScore} | Ø {avgScore}
          </span>
        </div>
      </div>

      {/* Progress Bar & Status */}
      <div className="rounded-xl bg-muted/30 px-3 py-2.5 space-y-1.5 shrink-0">
        <div className="flex items-center justify-between text-xs">
          <span className="font-semibold text-foreground flex items-center gap-1">
            <TrendingUp size={13} className="text-emerald-500" />
            {primaryItem?.name || "Institution"}
          </span>
          <span className="font-mono font-bold text-foreground">{score} GEO Score</span>
        </div>
        <div className="h-1.5 w-full rounded-full bg-muted overflow-hidden">
          <div
            className="h-full rounded-full bg-emerald-500 transition-all duration-300"
            style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
          />
        </div>
      </div>
    </div>
  );
}
