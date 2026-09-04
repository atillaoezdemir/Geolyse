"use client";

import React from "react";
import Link from "next/link";
import { Minus, TrendingDown, TrendingUp } from "lucide-react";
import { ProjectChangesContextData } from "../../../types";
import { cn } from "@/lib/utils";
import { getHistoricalComparison, getScore } from "./comparison";

function num(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return Number.isInteger(value) ? String(value) : value.toFixed(1);
}

export function DeltaKpiCardsWidget({ context }: { context: ProjectChangesContextData }) {
  const {
    projectId,
    locale,
    analytics,
    history,
    tasks,
    benchmarkMode = "previous",
  } = context;
  const isDe = locale === "de";

  const comparison = getHistoricalComparison(history, benchmarkMode);
  const currentScore = getScore(comparison.current, analytics, "current");
  const targetScore = getScore(comparison.target, analytics, "target");
  const activeScoreDelta =
    currentScore !== null && targetScore !== null ? currentScore - targetScore : null;

  const currentPageCount = comparison.current?.page_count ?? analytics?.current_page_count ?? 0;
  const prevPageCount = comparison.target?.page_count ?? analytics?.previous_page_count ?? 0;
  const pageDelta = currentPageCount - prevPageCount;

  const currentTasksCount =
    analytics?.current_open_recommendations ?? tasks?.summary?.open_recommendations ?? 0;
  const prevTasksCount = analytics?.previous_open_recommendations;
  const tasksDelta =
    prevTasksCount !== null && prevTasksCount !== undefined
      ? currentTasksCount - prevTasksCount
      : null;
  const urgentTasksCount = tasks?.summary?.high_priority_recommendations ?? 0;

  const pdfCount = analytics?.current_pdf_count ?? 0;
  const prevPdfCount = analytics?.previous_pdf_count ?? 0;
  const pdfAvg = analytics?.current_pdf_average;
  const prevPdfAvg = analytics?.previous_pdf_average;
  const hasPdf = pdfCount > 0 || (pdfAvg !== null && pdfAvg !== undefined);
  const pdfDelta =
    pdfAvg !== null && pdfAvg !== undefined && prevPdfAvg !== null && prevPdfAvg !== undefined
      ? pdfAvg - prevPdfAvg
      : null;

  return (
    <div className="grid gap-3 grid-cols-2 lg:grid-cols-4 h-full w-full auto-rows-fr">
      {/* Delta 1: Score Delta */}
      <div className="rounded-2xl border bg-card p-4 shadow-xs flex flex-col justify-between overflow-hidden min-w-0">
        <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground truncate">
          {isDe ? "GEO-Score Veränderung" : "GEO Score Delta"}
        </p>
        <div className="my-1.5 flex items-baseline gap-2">
          <span
            className={cn(
              "text-3xl font-black tracking-tight leading-none",
              activeScoreDelta !== null && activeScoreDelta > 0
                ? "text-emerald-600 dark:text-emerald-400"
                : activeScoreDelta !== null && activeScoreDelta < 0
                  ? "text-rose-600 dark:text-rose-400"
                  : "text-foreground",
            )}
          >
            {activeScoreDelta === null ? "—" : activeScoreDelta > 0 ? `+${num(activeScoreDelta)}` : activeScoreDelta === 0 ? "±0" : num(activeScoreDelta)}
          </span>
          <span
            className={cn(
              "inline-flex items-center gap-0.5 rounded-md px-1.5 py-0.5 text-[10px] font-bold shrink-0",
              activeScoreDelta !== null && activeScoreDelta > 0
                ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                : activeScoreDelta !== null && activeScoreDelta < 0
                  ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                  : "bg-muted text-muted-foreground",
            )}
          >
            {activeScoreDelta !== null && activeScoreDelta > 0 ? (
              <>
                <TrendingUp size={11} />
                <span>{isDe ? "Verbessert" : "Improved"}</span>
              </>
            ) : activeScoreDelta !== null && activeScoreDelta < 0 ? (
              <>
                <TrendingDown size={11} />
                <span>{isDe ? "Gesunken" : "Declined"}</span>
              </>
            ) : (
              <>
                <Minus size={11} />
                <span>{isDe ? "Stabil" : "Stable"}</span>
              </>
            )}
          </span>
        </div>
        <p className="text-[11px] text-muted-foreground truncate">
          {`${isDe ? "Aktuell" : "Current"}: ${num(currentScore)} · ${benchmarkMode === "previous" ? (isDe ? "Vorher" : "Prev") : "Baseline"}: ${num(targetScore)}`}
        </p>
      </div>

      {/* Delta 2: Scored Pages Delta */}
      <div className="rounded-2xl border bg-card p-4 shadow-xs flex flex-col justify-between overflow-hidden min-w-0">
        <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground truncate">
          {isDe ? "Bewertete Seiten" : "Scored Pages"}
        </p>
        <div className="my-1.5 flex items-baseline gap-2">
          <span className="text-3xl font-black tracking-tight text-foreground leading-none">
            {currentPageCount}
          </span>
          <span
            className={cn(
              "inline-flex items-center gap-0.5 rounded-md px-1.5 py-0.5 text-[10px] font-bold shrink-0",
              pageDelta > 0
                ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                : pageDelta < 0
                  ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                  : "bg-muted text-muted-foreground",
            )}
          >
            {pageDelta > 0
              ? `+${pageDelta} ${isDe ? "neu" : "new"}`
              : pageDelta < 0
                ? `${pageDelta} ${isDe ? "entfernt" : "removed"}`
                : "±0"}
          </span>
        </div>
        <p className="text-[11px] text-muted-foreground truncate">
          {isDe ? "Zuvor bewertet" : "Previously evaluated"}: {prevPageCount} {isDe ? "Seiten" : "pages"}
        </p>
      </div>

      {/* Delta 3: Tasks Delta */}
      <div className="rounded-2xl border bg-card p-4 shadow-xs flex flex-col justify-between overflow-hidden min-w-0">
        <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground truncate">
          {isDe ? "Offene Aufgaben" : "Open Tasks"}
        </p>
        <div className="my-1.5 flex items-baseline justify-between gap-1.5">
          <div className="flex items-baseline gap-1.5">
            <span className="text-3xl font-black tracking-tight text-foreground leading-none">
              {currentTasksCount}
            </span>
            {tasksDelta !== null && (
              <span
                className={cn(
                  "inline-flex items-center gap-0.5 rounded-md px-1.5 py-0.5 text-[10px] font-bold shrink-0",
                  tasksDelta < 0
                    ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                    : tasksDelta > 0
                      ? "bg-amber-500/10 text-amber-600 dark:text-amber-400"
                      : "bg-muted text-muted-foreground",
                )}
              >
                {tasksDelta < 0
                  ? `${Math.abs(tasksDelta)} ${isDe ? "gelöst" : "resolved"}`
                  : tasksDelta > 0
                    ? `+${tasksDelta} ${isDe ? "neu" : "new"}`
                    : "±0"}
              </span>
            )}
          </div>
          {urgentTasksCount > 0 && (
            <span className="rounded-md bg-destructive/10 px-1.5 py-0.5 text-[10px] font-bold text-destructive shrink-0">
              {urgentTasksCount} {isDe ? "dringend" : "urgent"}
            </span>
          )}
        </div>
        <Link
          href={`/${locale}/projects/${projectId}/recommendations`}
          className="text-[11px] font-semibold text-primary hover:underline inline-flex items-center gap-1 truncate"
        >
          {isDe ? "Aufgaben anzeigen →" : "View task queue →"}
        </Link>
      </div>

      {/* Delta 4: PDF Delta */}
      <div className="rounded-2xl border bg-card p-4 shadow-xs flex flex-col justify-between overflow-hidden min-w-0">
        <p className="text-xs font-semibold uppercase tracking-wider text-muted-foreground truncate">
          {isDe ? "PDF-Qualitätsindex" : "PDF Quality Index"}
        </p>
        {hasPdf ? (
          <>
            <div className="my-1.5 flex items-baseline gap-1.5">
              <span className="text-3xl font-black tracking-tight text-foreground leading-none">
                {num(pdfAvg)}
              </span>
              {pdfDelta !== null && (
                <span
                  className={cn(
                    "inline-flex items-center gap-0.5 rounded-md px-1.5 py-0.5 text-[10px] font-bold shrink-0",
                    pdfDelta > 0
                      ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                      : pdfDelta < 0
                        ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                        : "bg-muted text-muted-foreground",
                  )}
                >
                  {pdfDelta > 0 ? `+${num(pdfDelta)}` : pdfDelta === 0 ? "±0" : num(pdfDelta)}
                </span>
              )}
            </div>
            <p className="text-[11px] text-muted-foreground truncate">
              {pdfCount} {isDe ? "Dokumente" : "documents"} · {isDe ? "Vorher" : "Prev"}: {prevPdfCount}
            </p>
          </>
        ) : (
          <>
            <div className="my-1.5 flex items-baseline gap-1.5">
              <span className="text-3xl font-black tracking-tight text-foreground leading-none">
                0
              </span>
              <span className="rounded-md bg-muted px-1.5 py-0.5 text-[10px] font-semibold text-muted-foreground">
                {isDe ? "Keine PDFs" : "No PDFs"}
              </span>
            </div>
            <p className="text-[11px] text-muted-foreground truncate">
              {isDe ? "Keine PDF-Dateien analysiert" : "No PDF files parsed"}
            </p>
          </>
        )}
      </div>
    </div>
  );
}
