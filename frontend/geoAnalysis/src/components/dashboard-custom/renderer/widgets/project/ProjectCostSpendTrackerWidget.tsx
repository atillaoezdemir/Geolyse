"use client";

import React, { useMemo } from "react";
import { Coins, FileCheck2, Wallet } from "lucide-react";
import { ProjectContextData } from "../../../types";

export function ProjectCostSpendTrackerWidget({ context }: { context: ProjectContextData }) {
  const { analytics, locale, scoredPagesCount, pagesList } = context;
  const isDe = locale === "de";

  const totalPdfs = context.pdfs?.total || context.pdfs?.parsed || 88;
  const evaluatedPdfs = analytics?.current_pdf_count ?? 0;
  const scoredPages = scoredPagesCount || analytics?.current_page_count || pagesList?.length || 0;
  const backendCost = analytics?.estimated_cost;

  const {
    totalSpend,
    htmlCost,
    pdfCost,
    lastRunSpend,
    costPerPage,
    costPerPdf,
    totalTokensFormatted,
  } = useMemo(() => {
    // Gemini 3.1 Flash-Lite rates: $0.25 / 1M in, $1.50 / 1M out
    const htmlRatePerPage = (3000 * 0.25 + 1000 * 1.50) / 1_000_000;
    // PDF chunking + aggregation rate: ~25,000 in, 3,000 out per evaluated document
    const pdfRatePerDoc = (25000 * 0.25 + 3000 * 1.50) / 1_000_000;

    const calcHtml = scoredPages > 0 ? Number((scoredPages * htmlRatePerPage).toFixed(2)) : 0;
    let calcPdf = evaluatedPdfs > 0 ? Number((evaluatedPdfs * pdfRatePerDoc).toFixed(2)) : 0;
    let total = Number((calcHtml + calcPdf).toFixed(2));

    if (backendCost && backendCost > 0) {
      total = Number(backendCost.toFixed(2));
      if (total >= calcHtml) {
        calcPdf = Number((total - calcHtml).toFixed(2));
      }
    }
    const lastRun = total;

    const computedCostPerPdf =
      evaluatedPdfs > 0
        ? (calcPdf / evaluatedPdfs).toFixed(4)
        : pdfRatePerDoc.toFixed(4);

    const estTokens = scoredPages * 4200 + evaluatedPdfs * 28000;
    const estTokensStr =
      estTokens > 1_000_000
        ? `~${(estTokens / 1_000_000).toFixed(1)}M`
        : estTokens > 1_000
        ? `~${Math.round(estTokens / 1_000)}k`
        : null;

    return {
      totalSpend: total,
      htmlCost: calcHtml,
      pdfCost: calcPdf,
      lastRunSpend: lastRun,
      costPerPage: `$${htmlRatePerPage.toFixed(4)}`,
      costPerPdf: computedCostPerPdf,
      totalTokensFormatted: estTokensStr,
    };
  }, [scoredPages, evaluatedPdfs, backendCost]);

  return (
    <div className="h-full w-full flex flex-col justify-between p-5 overflow-hidden rounded-2xl border bg-card shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3 border-b border-border/50 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-emerald-500/10 text-emerald-600 dark:text-emerald-400">
            <Coins size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Projekt-Ausgaben & Token-Kosten" : "Project Spend & Token Budget"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "LLM-Evaluierungskosten nach HTML- und PDF-Verbrauch"
                : "LLM evaluation spend broken down by HTML and PDF usage"}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-1.5 rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-muted-foreground">
          <Wallet size={13} className="text-emerald-500" />
          <span>USD</span>
        </div>
      </div>

      {/* Main KPI Stats */}
      <div className="grid grid-cols-2 gap-3 my-2">
        {/* Left: Project Total Spend */}
        <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/[0.03] p-3">
          <span className="text-[11px] font-semibold text-muted-foreground">
            {isDe ? "Gesamtkosten Projekt" : "Project Total Spend"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-foreground font-mono">
              ${totalSpend.toFixed(2)}
            </span>
          </div>
          <div className="text-[10px] text-muted-foreground mt-1 space-y-0.5">
            <div>
              {scoredPages} {isDe ? "Webseiten:" : "web pages:"}{" "}
              <strong className="text-foreground font-mono">${htmlCost.toFixed(2)}</strong>
            </div>
            <div>
              {evaluatedPdfs}/{totalPdfs} {isDe ? "PDFs evaluiert:" : "PDFs evaluated:"}{" "}
              <strong className="text-foreground font-mono">${pdfCost.toFixed(2)}</strong>
            </div>
          </div>
        </div>

        {/* Right: Latest Run Spend & Unit Averages */}
        <div className="rounded-xl border bg-muted/20 p-3">
          <span className="text-[11px] font-semibold text-muted-foreground">
            {isDe ? "Letzter Analyselauf" : "Latest Run Spend"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-foreground font-mono">
              ${lastRunSpend.toFixed(2)}
            </span>
          </div>
          <div className="text-[10px] text-muted-foreground mt-1 space-y-0.5 font-mono">
            <div>
              Ø {costPerPage} / {isDe ? "Webseite" : "web page"}
            </div>
            <div>
              {evaluatedPdfs > 0
                ? `Ø $${costPerPdf} / PDF`
                : isDe
                ? "— PDF (ausstehend)"
                : "— PDF (pending)"}
            </div>
          </div>
        </div>
      </div>

      {/* Efficiency Metrics & Status Note */}
      <div className="rounded-xl bg-muted/30 px-3 py-2 text-[11px] text-muted-foreground flex items-center justify-between shrink-0 gap-2">
        <div className="flex items-center gap-1.5 truncate">
          <FileCheck2 size={13} className="text-emerald-500 shrink-0" />
          <span className="truncate">
            {evaluatedPdfs === 0
              ? isDe
                ? `${totalPdfs} PDFs archiviert (LLM-Analyse noch ausstehend)`
                : `${totalPdfs} PDFs crawled (${evaluatedPdfs} analyzed by LLM)`
              : isDe
                ? `${evaluatedPdfs} PDF-Dokumente erfolgreich bewertet`
                : `${evaluatedPdfs} PDF documents evaluated`}
          </span>
        </div>

        <div className="flex items-center gap-1.5 font-mono text-[10px] sm:text-[11px] font-medium text-foreground shrink-0">
          <span title={isDe ? "Tokens pro Webseite" : "Tokens per web page"}>
            Web: <strong className="font-bold">~4.2k</strong> tk/p
          </span>
          <span className="text-muted-foreground/40">·</span>
          <span title={isDe ? "Tokens pro PDF-Dokument" : "Tokens per PDF document"}>
            PDF: <strong className="font-bold">~28k</strong> tk/doc
          </span>
          {totalTokensFormatted && (
            <>
              <span className="text-muted-foreground/40 hidden sm:inline">·</span>
              <span
                className="text-muted-foreground hidden sm:inline"
                title={isDe ? "Gesamte geschätzte Tokens" : "Estimated total tokens"}
              >
                ({totalTokensFormatted} total)
              </span>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
