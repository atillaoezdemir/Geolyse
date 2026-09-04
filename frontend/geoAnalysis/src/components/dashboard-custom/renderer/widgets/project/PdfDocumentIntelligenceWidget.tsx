"use client";

import React from "react";
import Link from "next/link";
import { AlertCircle, CheckCircle2, FileText, Sparkles } from "lucide-react";
import { ProjectContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function PdfDocumentIntelligenceWidget({ context }: { context: ProjectContextData }) {
  const { pdfs, analytics, projectId, locale } = context;
  const isDe = locale === "de";

  const total = pdfs.total;
  const parsed = pdfs.parsed;
  const failed = pdfs.failed;
  const parseRate = total > 0 ? Math.round((parsed / total) * 100) : 100;
  const pdfScore = analytics?.current_pdf_average ?? null;

  return (
    <div className="h-full w-full flex flex-col justify-between p-5 overflow-hidden rounded-2xl border bg-card shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 border-b border-border/50 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-violet-500/10 text-violet-600 dark:text-violet-400">
            <FileText size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "PDF & Dokument-Intelligenz" : "PDF Document Intelligence"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Qualität und Extraktion akademischer PDF-Dokumente"
                : "Evaluation & extraction health of academic PDFs"}
            </p>
          </div>
        </div>

        <Link
          href={`/${locale}/projects/${projectId}/research`}
          className="rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-muted-foreground hover:bg-muted"
        >
          PDFs
        </Link>
      </div>

      {/* 2 KPI Stats */}
      <div className="grid grid-cols-2 gap-3 my-3">
        {/* PDF Score */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <span className="text-[11px] font-semibold text-muted-foreground flex items-center gap-1">
            <Sparkles size={11} className="text-violet-500" />
            {isDe ? "Ø PDF-Qualitätsscore" : "Avg PDF Quality Score"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-foreground">
              {pdfScore !== null ? pdfScore.toFixed(1) : "—"}
            </span>
            <span className="text-[10px] text-muted-foreground">/ 100</span>
          </div>
        </div>

        {/* Parsing Health */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <div className="flex items-center justify-between text-xs font-semibold text-muted-foreground">
            <span>{isDe ? "Extraktionsrate" : "Parse Rate"}</span>
            <span className={cn("font-bold", parseRate >= 90 ? "text-emerald-600" : "text-amber-600")}>
              {parseRate}%
            </span>
          </div>
          <div className="h-1.5 w-full rounded-full bg-muted overflow-hidden my-2">
            <div
              className={cn(
                "h-full rounded-full transition-all duration-300",
                parseRate >= 90 ? "bg-emerald-500" : "bg-amber-500",
              )}
              style={{ width: `${parseRate}%` }}
            />
          </div>
          <div className="flex items-center justify-between text-[11px] text-muted-foreground">
            <span>{parsed}/{total} {isDe ? "extrahiert" : "parsed"}</span>
            {failed > 0 ? (
              <span className="font-bold text-rose-500 flex items-center gap-0.5">
                <AlertCircle size={10} />
                {failed} {isDe ? "Fehler" : "err"}
              </span>
            ) : (
              <span className="text-emerald-600 flex items-center gap-0.5">
                <CheckCircle2 size={10} />
                OK
              </span>
            )}
          </div>
        </div>
      </div>

      {/* Footer Info */}
      <div className="flex items-center justify-between rounded-xl bg-muted/30 px-3 py-2 text-xs text-muted-foreground">
        <span>{isDe ? "Erfasste PDF-Dokumente:" : "Tracked PDF Documents:"}</span>
        <span className="font-mono font-bold text-foreground">{total} {isDe ? "Dokumente" : "files"}</span>
      </div>
    </div>
  );
}
