"use client";

import React from "react";
import Link from "next/link";
import { AlertCircle, CheckCircle2, Globe, Sparkles } from "lucide-react";
import { ProjectContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function CrawlIndexingHealthWidget({ context }: { context: ProjectContextData }) {
  const { urls, coveragePercent, scoredPagesCount, projectId, locale } = context;
  const isDe = locale === "de";

  const total = urls.total;
  const done = urls.done;
  const failed = urls.failed;
  const successRate = total > 0 ? Math.round((done / total) * 100) : 100;

  return (
    <div className="h-full w-full flex flex-col justify-between p-5 overflow-hidden rounded-2xl border bg-card shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 border-b border-border/50 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-sky-500/10 text-sky-600 dark:text-sky-400">
            <Globe size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Crawl- & Indexierungsstatus" : "Crawl & Indexing Health"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Status gecrawlter URLs und LLM-Bewertungsabdeckung"
                : "Status of crawled URLs and LLM evaluation coverage"}
            </p>
          </div>
        </div>

        <Link
          href={`/${locale}/projects/${projectId}/history`}
          className="rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-muted-foreground hover:bg-muted"
        >
          {isDe ? "Historie" : "History"}
        </Link>
      </div>

      {/* Main Stats Grid */}
      <div className="grid grid-cols-2 gap-3 my-3">
        {/* Success Rate */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <div className="flex items-center justify-between text-xs font-semibold text-muted-foreground">
            <span>{isDe ? "Crawl-Erfolgsrate" : "Crawl Success"}</span>
            <span className={cn("font-bold", successRate >= 90 ? "text-emerald-600" : "text-amber-600")}>
              {successRate}%
            </span>
          </div>
          <div className="h-1.5 w-full rounded-full bg-muted overflow-hidden my-2">
            <div
              className={cn(
                "h-full rounded-full transition-all duration-300",
                successRate >= 90 ? "bg-emerald-500" : "bg-amber-500",
              )}
              style={{ width: `${successRate}%` }}
            />
          </div>
          <div className="flex items-center justify-between text-[11px] text-muted-foreground">
            <span>{done}/{total} {isDe ? "URL fertig" : "URLs done"}</span>
            {failed > 0 ? (
              <span className="font-bold text-rose-500 flex items-center gap-0.5">
                <AlertCircle size={10} />
                {failed} {isDe ? "Fehler" : "failed"}
              </span>
            ) : (
              <span className="text-emerald-600 flex items-center gap-0.5">
                <CheckCircle2 size={10} />
                {isDe ? "Keine Fehler" : "0 errors"}
              </span>
            )}
          </div>
        </div>

        {/* Evaluation Coverage */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <div className="flex items-center justify-between text-xs font-semibold text-muted-foreground">
            <span>{isDe ? "GEO-Abdeckung" : "GEO Coverage"}</span>
            <span className="font-bold text-primary">{Math.round(coveragePercent)}%</span>
          </div>
          <div className="h-1.5 w-full rounded-full bg-muted overflow-hidden my-2">
            <div
              className="h-full rounded-full bg-primary transition-all duration-300"
              style={{ width: `${Math.min(100, Math.round(coveragePercent))}%` }}
            />
          </div>
          <div className="flex items-center justify-between text-[11px] text-muted-foreground">
            <span>{scoredPagesCount} {isDe ? "bewertet" : "scored"}</span>
            <span className="flex items-center gap-0.5 text-primary">
              <Sparkles size={10} />
              {total - scoredPagesCount} {isDe ? "ausstehend" : "pending"}
            </span>
          </div>
        </div>
      </div>

      {/* Footer Info */}
      <div className="flex items-center justify-between rounded-xl bg-muted/30 px-3 py-2 text-xs text-muted-foreground">
        <span>{isDe ? "Gesamte URL-Basis:" : "Total URL Index:"}</span>
        <span className="font-mono font-bold text-foreground">{total} {isDe ? "Seiten" : "pages"}</span>
      </div>
    </div>
  );
}
