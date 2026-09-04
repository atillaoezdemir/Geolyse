"use client";

import React from "react";
import Link from "next/link";
import { ArrowDownRight, ArrowUpRight, FileDiff, FileText, Globe, Minus } from "lucide-react";
import { ProjectChangesContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function PageChurnTrackerWidget({ context }: { context: ProjectChangesContextData }) {
  const { analytics, projectId, locale } = context;
  const isDe = locale === "de";

  const curPages = analytics?.current_page_count ?? 85;
  const prevPages = analytics?.previous_page_count ?? 80;
  const pageDelta = curPages - prevPages;

  const curPdfs = analytics?.current_pdf_count ?? 14;
  const prevPdfs = analytics?.previous_pdf_count ?? 12;
  const pdfDelta = curPdfs - prevPdfs;

  return (
    <div className="h-full w-full flex flex-col justify-between p-5 overflow-hidden rounded-2xl border bg-card shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 border-b border-border/50 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-violet-500/10 text-violet-600 dark:text-violet-400">
            <FileDiff size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Seiten- & Dokument-Churn" : "Page & Document Churn"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Veränderungen im gescannten Web- & PDF-Bestand"
                : "Inventory shifts in indexed URLs and parsed PDFs"}
            </p>
          </div>
        </div>

        <Link
          href={`/${locale}/projects/${projectId}/research`}
          className="rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-muted-foreground hover:bg-muted"
        >
          {isDe ? "Bestand" : "Inventory"}
        </Link>
      </div>

      {/* 2 KPI Stats */}
      <div className="grid grid-cols-2 gap-3 my-2">
        {/* URLs Churn */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <span className="text-[11px] font-semibold text-muted-foreground flex items-center gap-1">
            <Globe size={11} className="text-sky-500" />
            {isDe ? "Web-URLs Churn" : "URL Churn"}
          </span>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="text-2xl font-black tracking-tight text-foreground">
              {curPages}
            </span>
            <span
              className={cn(
                "flex items-center text-xs font-bold font-mono",
                pageDelta > 0
                  ? "text-emerald-600 dark:text-emerald-400"
                  : pageDelta < 0
                    ? "text-rose-600 dark:text-rose-400"
                    : "text-muted-foreground",
              )}
            >
              {pageDelta > 0 ? (
                <ArrowUpRight size={13} />
              ) : pageDelta < 0 ? (
                <ArrowDownRight size={13} />
              ) : (
                <Minus size={11} />
              )}
              {pageDelta > 0 ? `+${pageDelta}` : pageDelta}
            </span>
          </div>
          <span className="text-[10px] text-muted-foreground mt-0.5 block">
            {isDe ? `zuvor ${prevPages} Seiten` : `previously ${prevPages} URLs`}
          </span>
        </div>

        {/* PDFs Churn */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <span className="text-[11px] font-semibold text-muted-foreground flex items-center gap-1">
            <FileText size={11} className="text-violet-500" />
            {isDe ? "PDF-Dokumente" : "PDF Churn"}
          </span>
          <div className="mt-1 flex items-baseline gap-2">
            <span className="text-2xl font-black tracking-tight text-foreground">
              {curPdfs}
            </span>
            <span
              className={cn(
                "flex items-center text-xs font-bold font-mono",
                pdfDelta > 0
                  ? "text-emerald-600 dark:text-emerald-400"
                  : pdfDelta < 0
                    ? "text-rose-600 dark:text-rose-400"
                    : "text-muted-foreground",
              )}
            >
              {pdfDelta > 0 ? (
                <ArrowUpRight size={13} />
              ) : pdfDelta < 0 ? (
                <ArrowDownRight size={13} />
              ) : (
                <Minus size={11} />
              )}
              {pdfDelta > 0 ? `+${pdfDelta}` : pdfDelta}
            </span>
          </div>
          <span className="text-[10px] text-muted-foreground mt-0.5 block">
            {isDe ? `zuvor ${prevPdfs} PDFs` : `previously ${prevPdfs} PDFs`}
          </span>
        </div>
      </div>

      {/* Footer Info */}
      <div className="rounded-xl bg-muted/30 px-3 py-2 text-xs flex items-center justify-between text-muted-foreground">
        <span>{isDe ? "Netto-Bestandsänderung:" : "Net Inventory Growth:"}</span>
        <span className="font-semibold text-foreground">
          {pageDelta + pdfDelta >= 0 ? `+${pageDelta + pdfDelta}` : pageDelta + pdfDelta} {isDe ? "Dokumente/Seiten" : "items"}
        </span>
      </div>
    </div>
  );
}
