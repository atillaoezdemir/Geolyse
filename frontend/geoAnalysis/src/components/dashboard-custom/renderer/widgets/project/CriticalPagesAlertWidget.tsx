"use client";

import React, { useMemo } from "react";
import Link from "next/link";
import { AlertTriangle, ExternalLink } from "lucide-react";
import { ProjectContextData } from "../../../types";
import { cn } from "@/lib/utils";

function num(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return Number.isInteger(value) ? String(value) : value.toFixed(1);
}

export function CriticalPagesAlertWidget({ context }: { context: ProjectContextData }) {
  const { pagesList, projectId, locale } = context;
  const isDe = locale === "de";

  // Filter and sort pages with low scores (< 50 or ascending lowest score)
  const criticalPages = useMemo(() => {
    return [...pagesList]
      .filter((p) => p.score !== null && p.score !== undefined)
      .sort((a, b) => (a.score ?? 0) - (b.score ?? 0));
  }, [pagesList]);

  return (
    <div className="h-full w-full flex flex-col justify-between p-4 overflow-hidden rounded-2xl border bg-card shadow-xs">
      <div className="flex-1 flex flex-col min-h-0 h-full">
        {/* Header */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border/60 pb-3 shrink-0">
          <div className="flex items-center gap-2.5">
            <span className="flex size-8 shrink-0 items-center justify-center rounded-xl bg-rose-500/10 text-rose-600 dark:text-rose-400">
              <AlertTriangle size={16} />
            </span>
            <div>
              <h2 className="text-base font-bold tracking-tight text-foreground">
                {isDe ? "Kritische Seiten (Handlungsbedarf)" : "Critical Pages & Low Scores"}
              </h2>
              <p className="mt-0.5 text-xs text-muted-foreground">
                {isDe
                  ? "Seiten mit den niedrigsten GEO-Scores zur dringenden Optimierung"
                  : "Lowest scoring pages requiring urgent content optimization"}
              </p>
            </div>
          </div>
          <Link
            href={`/${locale}/projects/${projectId}/research`}
            className="inline-flex items-center gap-1.5 rounded-xl border border-border bg-background px-3 py-1 text-xs font-semibold text-foreground transition hover:bg-muted"
          >
            <span>{isDe ? "Alle Seiten" : "View all"}</span>
            <ExternalLink size={12} />
          </Link>
        </div>

        {/* List of critical pages */}
        <div className="mt-2 flex-1 min-h-0 overflow-y-auto divide-y divide-border/50 pr-1">
          {criticalPages.length > 0 ? (
            criticalPages.slice(0, 7).map((page) => {
              const scoreVal = page.score ?? 0;
              const isUrgent = scoreVal < 40;

              return (
                <div
                  key={page.page_id}
                  className="group flex items-center justify-between gap-2.5 py-2.5 transition hover:bg-muted/30 px-1 rounded-lg"
                >
                  <div className="min-w-0 flex-1 space-y-0.5">
                    <div className="flex items-center gap-2">
                      <Link
                        href={`/${locale}/projects/${projectId}/research/pages/${page.page_id}`}
                        className="truncate text-xs font-bold text-foreground group-hover:text-primary transition-colors max-w-[80%]"
                      >
                        {page.title || page.url}
                      </Link>
                      {page.content_type ? (
                        <span className="shrink-0 rounded bg-muted/80 px-1.5 py-0.2 text-[9px] font-mono text-muted-foreground">
                          {page.content_type}
                        </span>
                      ) : null}
                    </div>
                    <p className="truncate text-[10px] text-muted-foreground font-mono">
                      {page.url}
                    </p>
                  </div>

                  <div className="flex items-center gap-2 shrink-0">
                    {page.open_recommendation_count > 0 ? (
                      <span className="rounded-md bg-amber-500/10 px-1.5 py-0.5 text-[10px] font-medium text-amber-700 dark:text-amber-400">
                        {page.open_recommendation_count} {isDe ? "Aufg." : "tasks"}
                      </span>
                    ) : null}

                    <div
                      className={cn(
                        "flex items-center gap-1 rounded-lg px-2 py-0.5 text-xs font-black font-mono",
                        isUrgent
                          ? "bg-rose-500/15 text-rose-600 dark:text-rose-400"
                          : "bg-amber-500/15 text-amber-600 dark:text-amber-400",
                      )}
                    >
                      <span>{num(page.score)}</span>
                    </div>
                  </div>
                </div>
              );
            })
          ) : (
            <div className="flex h-32 items-center justify-center text-xs text-muted-foreground text-center">
              {isDe
                ? "Keine kritischen Seiten mit niedrigem Score gefunden."
                : "No critical low-scoring pages detected."}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
