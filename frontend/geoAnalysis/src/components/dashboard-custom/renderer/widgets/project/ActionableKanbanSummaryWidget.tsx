"use client";

import React from "react";
import Link from "next/link";
import { AlertTriangle, ArrowRight, CheckCircle2, CheckSquare, ListTodo } from "lucide-react";
import { ProjectContextData } from "../../../types";

export function ActionableKanbanSummaryWidget({ context }: { context: ProjectContextData }) {
  const { tasks, projectId, locale } = context;
  const isDe = locale === "de";

  const openRecs = tasks?.summary?.open_recommendations ?? 0;
  const highPriorityRecs = tasks?.summary?.high_priority_recommendations ?? 0;
  const normalPriorityRecs = Math.max(0, openRecs - highPriorityRecs);

  return (
    <div className="h-full w-full flex flex-col justify-between p-5 overflow-hidden rounded-2xl border bg-card shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 border-b border-border/50 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-violet-500/10 text-violet-600 dark:text-violet-400">
            <CheckSquare size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Handlungsempfehlungen & Aufgaben" : "Recommendations & Tasks"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Offene Optimierungsvorschläge des LLM-Pipelines"
                : "Open actionable recommendations from LLM evaluations"}
            </p>
          </div>
        </div>

        <Link
          href={`/${locale}/projects/${projectId}/recommendations`}
          className="inline-flex items-center gap-1 rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-foreground hover:bg-muted"
        >
          <span>{isDe ? "Verwalten" : "Manage"}</span>
          <ArrowRight size={12} />
        </Link>
      </div>

      {/* 2 KPI Stats */}
      <div className="grid grid-cols-2 gap-3 my-2">
        {/* High Priority */}
        <div className="rounded-xl border border-rose-500/20 bg-rose-500/[0.03] p-3">
          <span className="text-[11px] font-semibold text-muted-foreground flex items-center gap-1">
            <AlertTriangle size={12} className="text-rose-500" />
            {isDe ? "Hohe Priorität" : "High Priority"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-rose-600 dark:text-rose-400">
              {highPriorityRecs}
            </span>
            <span className="text-[10px] text-muted-foreground">{isDe ? "kritisch" : "critical"}</span>
          </div>
        </div>

        {/* Regular / Standard */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <span className="text-[11px] font-semibold text-muted-foreground flex items-center gap-1">
            <ListTodo size={12} className="text-primary" />
            {isDe ? "Offene Aufgaben" : "Total Open"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-foreground">
              {openRecs}
            </span>
            <span className="text-[10px] text-muted-foreground">
              ({normalPriorityRecs} {isDe ? "normal" : "standard"})
            </span>
          </div>
        </div>
      </div>

      {/* Bottom Status Banner */}
      <div className="rounded-xl bg-muted/30 px-3 py-2 text-xs flex items-center justify-between">
        <span className="text-muted-foreground">
          {openRecs > 0
            ? isDe
              ? `${openRecs} Aufgaben warten auf Umsetzung`
              : `${openRecs} tasks ready for implementation`
            : isDe
              ? "Alle Empfehlungen abgeschlossen"
              : "All recommendations resolved"}
        </span>
        {openRecs === 0 ? (
          <CheckCircle2 size={14} className="text-emerald-500 shrink-0" />
        ) : null}
      </div>
    </div>
  );
}
