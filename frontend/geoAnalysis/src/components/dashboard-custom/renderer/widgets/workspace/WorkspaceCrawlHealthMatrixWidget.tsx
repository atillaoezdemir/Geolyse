"use client";

import React, { useMemo } from "react";
import Link from "next/link";
import { AlertTriangle, CheckCircle2, FileText, Globe, ShieldCheck } from "lucide-react";
import { WorkspaceContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function WorkspaceCrawlHealthMatrixWidget({ context }: { context: WorkspaceContextData }) {
  const { overview, locale } = context;
  const isDe = locale === "de";

  const totalUrls = overview.projects.reduce((acc, p) => acc + p.urls_total, 0);
  const doneUrls = overview.projects.reduce((acc, p) => acc + p.urls_done, 0);
  const failedUrls = overview.projects.reduce((acc, p) => acc + p.urls_failed, 0);

  const totalPdfs = overview.projects.reduce((acc, p) => acc + p.pdfs_total, 0);
  const parsedPdfs = overview.projects.reduce((acc, p) => acc + p.pdfs_parsed, 0);
  const failedPdfs = overview.projects.reduce((acc, p) => acc + p.pdfs_failed, 0);

  const urlSuccessRate = totalUrls > 0 ? Math.round((doneUrls / totalUrls) * 100) : 100;
  const pdfSuccessRate = totalPdfs > 0 ? Math.round((parsedPdfs / totalPdfs) * 100) : 100;

  // Projects with issues sorted first
  const projectsWithIssues = useMemo(() => {
    return [...overview.projects].sort((a, b) => {
      const aFailures = a.urls_failed + a.pdfs_failed;
      const bFailures = b.urls_failed + b.pdfs_failed;
      return bFailures - aFailures;
    });
  }, [overview.projects]);

  const totalFailures = failedUrls + failedPdfs;

  return (
    <article className="h-full w-full overflow-hidden flex flex-col justify-between rounded-2xl border bg-card p-5 shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-violet-500/10 text-violet-600 dark:text-violet-400">
            <ShieldCheck size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Crawl- & PDF-Datenintegrität" : "Crawl & PDF Data Health"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Erfolgsraten und Fehlerquote bei URLs und PDF-Dokumenten"
                : "Success rates and failure metrics across pages and PDFs"}
            </p>
          </div>
        </div>

        {totalFailures > 0 ? (
          <span className="flex items-center gap-1 rounded-lg bg-amber-500/10 px-2.5 py-1 text-xs font-bold text-amber-600 dark:text-amber-400">
            <AlertTriangle size={12} />
            {totalFailures} {isDe ? "Fehler" : "failures"}
          </span>
        ) : (
          <span className="flex items-center gap-1 rounded-lg bg-emerald-500/10 px-2.5 py-1 text-xs font-semibold text-emerald-600 dark:text-emerald-400">
            <CheckCircle2 size={12} />
            100% {isDe ? "Gesund" : "Healthy"}
          </span>
        )}
      </div>

      {/* 2 KPI Metrics */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 my-2">
        {/* URLs Health Card */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <div className="flex items-center justify-between text-xs font-semibold text-muted-foreground mb-1">
            <span className="flex items-center gap-1">
              <Globe size={13} className="text-sky-500" />
              {isDe ? "Webseiten (URLs)" : "Web Pages (URLs)"}
            </span>
            <span className="font-bold text-foreground">{urlSuccessRate}%</span>
          </div>
          <div className="h-1.5 w-full rounded-full bg-muted overflow-hidden my-1.5">
            <div
              className={cn(
                "h-full rounded-full transition-all duration-300",
                urlSuccessRate >= 90 ? "bg-emerald-500" : urlSuccessRate >= 70 ? "bg-amber-500" : "bg-rose-500",
              )}
              style={{ width: `${urlSuccessRate}%` }}
            />
          </div>
          <div className="flex items-center justify-between text-[10px] text-muted-foreground">
            <span>{doneUrls} {isDe ? "erfolgreich" : "done"}</span>
            <span className={failedUrls > 0 ? "font-bold text-rose-500" : ""}>
              {failedUrls} {isDe ? "fehlgeschlagen" : "failed"}
            </span>
          </div>
        </div>

        {/* PDFs Health Card */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <div className="flex items-center justify-between text-xs font-semibold text-muted-foreground mb-1">
            <span className="flex items-center gap-1">
              <FileText size={13} className="text-violet-500" />
              {isDe ? "PDF-Dokumente" : "PDF Documents"}
            </span>
            <span className="font-bold text-foreground">{pdfSuccessRate}%</span>
          </div>
          <div className="h-1.5 w-full rounded-full bg-muted overflow-hidden my-1.5">
            <div
              className={cn(
                "h-full rounded-full transition-all duration-300",
                pdfSuccessRate >= 90 ? "bg-emerald-500" : pdfSuccessRate >= 70 ? "bg-amber-500" : "bg-rose-500",
              )}
              style={{ width: `${pdfSuccessRate}%` }}
            />
          </div>
          <div className="flex items-center justify-between text-[10px] text-muted-foreground">
            <span>{parsedPdfs} {isDe ? "extrahiert" : "parsed"}</span>
            <span className={failedPdfs > 0 ? "font-bold text-rose-500" : ""}>
              {failedPdfs} {isDe ? "fehlgeschlagen" : "failed"}
            </span>
          </div>
        </div>
      </div>

      {/* Projects List with Failures */}
      <div className="flex-1 min-h-0 overflow-y-auto space-y-1.5 pr-1 my-1">
        <div className="text-[11px] font-semibold text-muted-foreground mb-1">
          {isDe ? "Projekt-Aufschlüsselung" : "Project Breakdown"}
        </div>
        {projectsWithIssues.slice(0, 4).map((p) => {
          const failures = p.urls_failed + p.pdfs_failed;
          return (
            <Link
              key={p.project.id}
              href={`/${locale}/projects/${p.project.id}/overview`}
              className="group flex items-center justify-between gap-2 rounded-lg p-1.5 transition-colors hover:bg-muted/40 text-xs"
            >
              <span className="font-semibold text-foreground group-hover:text-primary transition-colors truncate max-w-[65%]">
                {p.project.name}
              </span>
              <div className="flex items-center gap-2 shrink-0 text-[11px]">
                <span className="text-muted-foreground">
                  {p.urls_done}/{p.urls_total} URLs
                </span>
                {failures > 0 ? (
                  <span className="rounded bg-rose-500/10 px-1.5 py-0.5 font-bold text-rose-600 dark:text-rose-400">
                    {failures} {isDe ? "Fehler" : "err"}
                  </span>
                ) : (
                  <span className="rounded bg-emerald-500/10 px-1.5 py-0.5 text-emerald-600 dark:text-emerald-400">
                    OK
                  </span>
                )}
              </div>
            </Link>
          );
        })}
      </div>
    </article>
  );
}
