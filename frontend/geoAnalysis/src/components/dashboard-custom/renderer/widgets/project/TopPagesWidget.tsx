"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, ExternalLink } from "lucide-react";
import { ProjectContextData } from "../../../types";
import { cn } from "@/lib/utils";

function num(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return Number.isInteger(value) ? String(value) : value.toFixed(1);
}

export function TopPagesWidget({ context }: { context: ProjectContextData }) {
  const { pagesList, projectId, locale } = context;
  const isDe = locale === "de";

  return (
    <div className="h-full w-full flex flex-col justify-between p-4 overflow-hidden">
      <div className="flex-1 flex flex-col min-h-0 h-full">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border/60 pb-3 shrink-0">
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Top-Seiten nach GEO-Score" : "Top Scored Pages"}
            </h2>
            <p className="mt-0.5 text-xs text-muted-foreground">
              {isDe ? "Gescannte Seiten sortiert nach individuellem GEO-Score" : "Scanned URLs ranked by individual GEO score"}
            </p>
          </div>
          <Link
            href={`/${locale}/projects/${projectId}/research`}
            className="inline-flex items-center gap-1.5 rounded-xl border border-border bg-background px-3.5 py-1.5 text-xs font-semibold text-foreground transition hover:bg-muted"
          >
            <span>{isDe ? "Alle untersuchen" : "Explore all"}</span>
            <ExternalLink size={12} />
          </Link>
        </div>

        <div className="mt-3 flex-1 min-h-0 h-full overflow-y-auto divide-y divide-border/60">
          {pagesList.length > 0 ? (
            pagesList.slice(0, 10).map((page) => (
              <div
                key={page.page_id}
                className="group flex flex-wrap items-center justify-between gap-3 py-3 transition hover:bg-muted/30 -mx-2 px-2 rounded-xl"
              >
                <div className="min-w-0 max-w-2xl space-y-0.5">
                  <div className="flex flex-wrap items-center gap-2">
                    <Link
                      href={`/${locale}/projects/${projectId}/research/pages/${page.page_id}`}
                      className="truncate text-xs font-bold text-foreground group-hover:text-primary transition-colors"
                    >
                      {page.title || page.url}
                    </Link>
                    {page.content_type && (
                      <span className="rounded-md border border-border/60 bg-muted/60 px-1.5 py-0.5 text-[9px] font-medium text-muted-foreground">
                        {page.content_type}
                      </span>
                    )}
                  </div>
                  <p className="truncate text-[11px] text-muted-foreground font-mono">
                    {page.url}
                  </p>
                </div>

                <div className="flex items-center gap-3 shrink-0">
                  {page.open_recommendation_count > 0 && (
                    <span className="rounded-lg bg-amber-500/10 px-2 py-0.5 text-[11px] font-medium text-amber-700 dark:text-amber-300">
                      {page.open_recommendation_count} {isDe ? "Aufgaben" : "tasks"}
                    </span>
                  )}
                  <div className="flex items-center gap-1.5 rounded-xl bg-muted px-2.5 py-1">
                    <span className="text-[11px] text-muted-foreground">{isDe ? "Score" : "Score"}:</span>
                    <strong
                      className={cn(
                        "text-xs font-bold",
                        (page.score ?? 0) >= 70
                          ? "text-emerald-600 dark:text-emerald-400"
                          : (page.score ?? 0) >= 40
                            ? "text-amber-600 dark:text-amber-400"
                            : "text-rose-600 dark:text-rose-400",
                      )}
                    >
                      {num(page.score)}
                    </strong>
                  </div>
                  <Link
                    href={`/${locale}/projects/${projectId}/research/pages/${page.page_id}`}
                    className="text-muted-foreground group-hover:text-primary transition-colors"
                  >
                    <ArrowRight size={14} />
                  </Link>
                </div>
              </div>
            ))
          ) : (
            <p className="py-6 text-center text-xs text-muted-foreground">
              {isDe ? "Noch keine gescannten Seiten gefunden." : "No scanned pages found yet."}
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
