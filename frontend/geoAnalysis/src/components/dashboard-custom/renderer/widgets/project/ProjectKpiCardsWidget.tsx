"use client";

import React from "react";
import Link from "next/link";
import { ProjectContextData } from "../../../types";

function num(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return Number.isInteger(value) ? String(value) : value.toFixed(1);
}

export function ProjectKpiCardsWidget({ context }: { context: ProjectContextData }) {
  const {
    projectId,
    locale,
    overallScore,
    scoredPagesCount,
    coveragePercent,
    urls,
    pdfs,
    tasks,
    analytics,
  } = context;

  const isDe = locale === "de";
  const scoreVal = overallScore !== null ? Math.round(overallScore) : null;

  return (
    <div className="grid gap-3 grid-cols-2 lg:grid-cols-4 h-full w-full auto-rows-fr">
      {/* KPI 1: Overall Project GEO Score */}
      <div className="rounded-2xl border bg-card p-4 shadow-xs flex flex-col justify-between overflow-hidden min-w-0">
        <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground truncate">
          {isDe ? "Gesamt-GEO-Score" : "Overall GEO Score"}
        </p>
        <div className="my-1.5 flex items-baseline gap-1.5">
          <span className="text-3xl font-black tracking-tight text-foreground leading-none">
            {scoreVal ?? "—"}
          </span>
          {scoreVal !== null && (
            <span className="text-[11px] font-semibold text-muted-foreground">/ 100</span>
          )}
        </div>
        <div className="space-y-1">
          <div className="flex items-center justify-between text-[11px] text-muted-foreground">
            <span className="truncate">
              {scoredPagesCount} {isDe ? "Seiten bewertet" : "pages scored"}
            </span>
            <span>{coveragePercent}%</span>
          </div>
          <div className="h-1 w-full overflow-hidden rounded-full bg-muted">
            <div
              className="h-full rounded-full bg-primary transition-all duration-500"
              style={{ width: `${Math.min(100, Math.max(5, coveragePercent))}%` }}
            />
          </div>
        </div>
      </div>

      {/* KPI 2: Crawl & Documents */}
      <div className="rounded-2xl border bg-card p-4 shadow-xs flex flex-col justify-between overflow-hidden min-w-0">
        <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground truncate">
          {isDe ? "Crawl & Seiten-Status" : "Crawl & Page Health"}
        </p>
        <div className="my-1.5 flex items-baseline gap-1.5">
          <span className="text-3xl font-black tracking-tight text-foreground leading-none">
            {urls.done}
          </span>
          <span className="text-[11px] font-medium text-muted-foreground">/ {urls.total} URLs</span>
        </div>
        <div className="flex items-center justify-between text-[11px] text-muted-foreground">
          <span className="truncate">
            {pdfs.parsed} {isDe ? "PDFs" : "PDFs"}
          </span>
          <span className={urls.failed + pdfs.failed > 0 ? "text-destructive font-semibold" : ""}>
            {urls.failed + pdfs.failed} {isDe ? "Fehler" : "failures"}
          </span>
        </div>
      </div>

      {/* KPI 3: Action Priority Queue */}
      <div className="rounded-2xl border bg-card p-4 shadow-xs flex flex-col justify-between overflow-hidden min-w-0">
        <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground truncate">
          {isDe ? "Handlungsempfehlungen" : "Priority Actions"}
        </p>
        <div className="my-1.5 flex items-baseline justify-between gap-1.5">
          <div className="flex items-baseline gap-1">
            <span className="text-3xl font-black tracking-tight text-foreground leading-none">
              {tasks?.summary.open_recommendations ?? analytics?.current_open_recommendations ?? 0}
            </span>
            <span className="text-[11px] text-muted-foreground">{isDe ? "offen" : "open"}</span>
          </div>
          {(tasks?.summary.high_priority_recommendations ?? 0) > 0 && (
            <span className="rounded-md bg-destructive/10 px-1.5 py-0.5 text-[10px] font-bold text-destructive shrink-0">
              {tasks?.summary.high_priority_recommendations} {isDe ? "dringend" : "urgent"}
            </span>
          )}
        </div>
        <Link
          href={`/${locale}/projects/${projectId}/recommendations`}
          className="text-[11px] font-semibold text-primary hover:underline inline-flex items-center gap-1 truncate"
        >
          {isDe ? "Empfehlungen öffnen →" : "View recommendations →"}
        </Link>
      </div>

      {/* KPI 4: PDF Intelligence Quality */}
      <div className="rounded-2xl border bg-card p-4 shadow-xs flex flex-col justify-between overflow-hidden min-w-0">
        <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground truncate">
          {isDe ? "PDF-Qualitätsindex" : "PDF Quality Index"}
        </p>
        <div className="my-1.5 flex items-baseline gap-1.5">
          <span className="text-3xl font-black tracking-tight text-foreground leading-none">
            {analytics?.current_pdf_average !== null && analytics?.current_pdf_average !== undefined
              ? num(analytics.current_pdf_average)
              : "—"}
          </span>
          {analytics?.current_pdf_average !== null && analytics?.current_pdf_average !== undefined && (
            <span className="text-[11px] font-semibold text-muted-foreground">/ 100</span>
          )}
        </div>
        <p className="text-[11px] text-muted-foreground truncate">
          {analytics?.current_pdf_count ?? pdfs.parsed ?? 0} {isDe ? "Dokumente analysiert" : "documents analyzed"}
        </p>
      </div>
    </div>
  );
}
