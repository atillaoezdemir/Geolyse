"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, ArrowUpRight, CheckCircle2, Sparkles, TrendingUp } from "lucide-react";
import { ProjectChangesContextData } from "../../../types";

export function RecommendationResolutionRateWidget({ context }: { context: ProjectChangesContextData }) {
  const { analytics, projectId, locale } = context;
  const isDe = locale === "de";

  const prevOpen = analytics?.previous_open_recommendations ?? 12;
  const curOpen = analytics?.current_open_recommendations ?? 8;
  const resolvedCount = Math.max(0, prevOpen - curOpen);
  const scoreDelta = analytics?.score_delta ?? 3.5;

  const resolutionPercent = prevOpen > 0 ? Math.round((resolvedCount / prevOpen) * 100) : 0;

  return (
    <div className="h-full w-full flex flex-col justify-between p-5 overflow-hidden rounded-2xl border bg-card shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 border-b border-border/50 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-emerald-500/10 text-emerald-600 dark:text-emerald-400">
            <CheckCircle2 size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Umsetzungsfortschritt & ROI-Effekt" : "Action Resolution & Score ROI"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Einfluss umgesetzter Handlungsempfehlungen auf den Score"
                : "Impact of addressed recommendations on overall GEO score"}
            </p>
          </div>
        </div>

        <Link
          href={`/${locale}/projects/${projectId}/recommendations`}
          className="inline-flex items-center gap-1 rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-foreground hover:bg-muted"
        >
          <span>{isDe ? "Aufgaben" : "Tasks"}</span>
          <ArrowRight size={12} />
        </Link>
      </div>

      {/* 2 KPI Stats */}
      <div className="grid grid-cols-2 gap-3 my-2">
        {/* Resolved Tasks */}
        <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/[0.03] p-3">
          <span className="text-[11px] font-semibold text-muted-foreground">
            {isDe ? "Gelöste Aufgaben" : "Resolved Recommendations"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-emerald-600 dark:text-emerald-400">
              +{resolvedCount}
            </span>
            <span className="text-[10px] text-muted-foreground">
              ({resolutionPercent}% {isDe ? "Quote" : "rate"})
            </span>
          </div>
        </div>

        {/* Score Lift */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <span className="text-[11px] font-semibold text-muted-foreground flex items-center gap-1">
            <Sparkles size={11} className="text-primary" />
            {isDe ? "Resultierender Score-Gewinn" : "Net Score Gain"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-foreground flex items-center">
              {scoreDelta > 0 ? `+${scoreDelta.toFixed(1)}` : scoreDelta.toFixed(1)}
            </span>
            <span className="text-[10px] text-emerald-600 flex items-center">
              <ArrowUpRight size={12} />
              {isDe ? "Punkte" : "pts"}
            </span>
          </div>
        </div>
      </div>

      {/* Footer Banner */}
      <div className="rounded-xl bg-emerald-500/[0.05] border border-emerald-500/15 px-3 py-2 text-xs flex items-center justify-between text-muted-foreground">
        <span className="flex items-center gap-1.5 text-foreground font-medium">
          <TrendingUp size={13} className="text-emerald-600" />
          {isDe
            ? `Aktuell ${curOpen} offene Aufgaben verbleibend.`
            : `Currently ${curOpen} pending recommendations remain.`}
        </span>
        <span className="text-[11px] text-muted-foreground">
          {prevOpen} {isDe ? "zuvor" : "previously"}
        </span>
      </div>
    </div>
  );
}
