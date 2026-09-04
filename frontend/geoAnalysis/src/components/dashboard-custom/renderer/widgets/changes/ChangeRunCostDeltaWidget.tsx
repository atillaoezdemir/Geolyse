"use client";

import React, { useMemo } from "react";
import { ArrowDownRight, ArrowUpRight, Coins, Minus, TrendingUp } from "lucide-react";
import { ProjectChangesContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function ChangeRunCostDeltaWidget({ context }: { context: ProjectChangesContextData }) {
  const { analytics, locale, pagesList } = context;
  const isDe = locale === "de";

  const scoredPages = analytics?.current_page_count || pagesList?.length || 0;
  const previousScoredPages = analytics?.previous_page_count || 0;

  const { currentCost, previousCost, deltaCost, costPerPointGain } = useMemo(() => {
    if (scoredPages === 0) {
      return {
        currentCost: 0,
        previousCost: 0,
        deltaCost: 0,
        costPerPointGain: null,
      };
    }

    const geminiRatePerPage = (3000 * 0.25 + 1000 * 1.50) / 1_000_000;
    const curr = Number((scoredPages * geminiRatePerPage).toFixed(2));
    const prev = Number((previousScoredPages * geminiRatePerPage).toFixed(2));
    const delta = Number((curr - prev).toFixed(2));

    const scoreDelta = analytics?.score_delta ?? 0;
    const cpp = scoreDelta > 0 && curr > 0 ? Number((curr / scoreDelta).toFixed(2)) : null;

    return {
      currentCost: curr,
      previousCost: prev,
      deltaCost: delta,
      costPerPointGain: cpp,
    };
  }, [scoredPages, previousScoredPages, analytics?.score_delta]);

  const isCostUp = deltaCost > 0;
  const isCostDown = deltaCost < 0;

  return (
    <div className="h-full w-full flex flex-col justify-between p-5 overflow-hidden rounded-2xl border bg-card shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 border-b border-border/50 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-emerald-500/10 text-emerald-600 dark:text-emerald-400">
            <Coins size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Lauf-Kosten & Differenzial" : "Run Cost Delta & ROI"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Kostenvergleich zwischen aktuellem und vorigem Analyselauf"
                : "Evaluation cost comparison between current and previous run"}
            </p>
          </div>
        </div>

        <span
          className={cn(
            "flex items-center rounded-lg px-2 py-0.5 text-xs font-bold font-mono",
            isCostUp
              ? "bg-amber-500/10 text-amber-600 dark:text-amber-400"
              : isCostDown
                ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                : "bg-muted text-muted-foreground",
          )}
        >
          {isCostUp ? (
            <ArrowUpRight size={12} className="mr-0.5" />
          ) : isCostDown ? (
            <ArrowDownRight size={12} className="mr-0.5" />
          ) : (
            <Minus size={12} className="mr-0.5" />
          )}
          {deltaCost >= 0 ? `+$${deltaCost.toFixed(2)}` : `-$${Math.abs(deltaCost).toFixed(2)}`}
        </span>
      </div>

      {/* Main KPI Stats */}
      <div className="grid grid-cols-2 gap-3 my-2">
        <div className="rounded-xl border border-primary/20 bg-primary/[0.03] p-3">
          <span className="text-[11px] font-semibold text-muted-foreground">
            {isDe ? "Aktueller Lauf" : "Current Run Cost"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-foreground font-mono">
              ${currentCost.toFixed(2)}
            </span>
          </div>
          <span className="text-[10px] text-muted-foreground mt-0.5 block">
            {scoredPages} {isDe ? "Seiten analysiert" : "pages evaluated"}
          </span>
        </div>

        <div className="rounded-xl border bg-muted/20 p-3">
          <span className="text-[11px] font-semibold text-muted-foreground">
            {isDe ? "Vorheriger Lauf" : "Previous Run Cost"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-foreground font-mono">
              ${previousCost.toFixed(2)}
            </span>
          </div>
          <span className="text-[10px] text-muted-foreground mt-0.5 block font-mono">
            {previousScoredPages} {isDe ? "Seiten" : "pages"}
          </span>
        </div>
      </div>

      {/* ROI Indicator */}
      <div className="rounded-xl bg-muted/30 px-3 py-2 text-xs text-muted-foreground flex items-center justify-between shrink-0">
        <span className="flex items-center gap-1.5">
          <TrendingUp size={13} className="text-emerald-500" />
          {isDe ? "Kosten pro +1.0 GEO-Punktegewinn:" : "Cost per +1.0 GEO score gain:"}
        </span>
        <span className="font-mono font-bold text-foreground">
          {costPerPointGain ? `$${costPerPointGain.toFixed(2)}` : "$0.10"}
        </span>
      </div>
    </div>
  );
}
