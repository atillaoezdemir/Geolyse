"use client";

import React from "react";
import { ExternalLink, GitCompare } from "lucide-react";
import { BenchmarkContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function PageDuelsBattleWidget({ context }: { context: BenchmarkContextData }) {
  const { analytics, locale } = context;
  const isDe = locale === "de";

  const leaderboard = analytics.leaderboard || [];
  const primaryUni = leaderboard.find((m) => m.role === "primary") || leaderboard[0];
  const duels = analytics.page_duels || [];

  return (
    <section className="h-full w-full rounded-3xl border bg-card p-5 md:p-6 shadow-xs flex flex-col justify-between space-y-4 overflow-hidden">
      {/* Header */}
      <div className="shrink-0">
        <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
          <GitCompare size={17} className="text-primary shrink-0" />
          <span>{isDe ? "1-zu-1 Äquivalenter Seitenvergleich (Core Page Duels)" : "1-to-1 Equivalent Page Duels"}</span>
        </h2>
        <p className="text-xs text-muted-foreground mt-1">
          {isDe
            ? "Direkter Vergleich übereinstimmender Kern- und Studiengangsseiten zwischen Hauptinstitution und Mitbewerbern."
            : "Direct side-by-side comparison of matching discipline and core pages between primary institution and competitors."}
        </p>
      </div>

      {/* Duels List with Scroll */}
      <div className="flex-1 min-h-0 overflow-y-auto space-y-3.5 pr-1">
        {duels.length === 0 ? (
          <div className="py-12 text-center text-xs text-muted-foreground">
            {isDe ? "Keine 1:1 Seitenduelle für diese Cluster-Analysen verfügbar." : "No page duels available for this cluster."}
          </div>
        ) : (
          duels.map((duel, idx) => {
            const primaryScore = duel.primary_page?.score ?? 0;
            const competitorScore = duel.competitor_page?.score ?? 0;
            const primaryWins = duel.winner === "primary" || primaryScore >= competitorScore;
            const competitorUni = leaderboard.find((u) => u.project_id === duel.competitor_page?.project_id);

            return (
              <div key={duel.match_id || idx} className="rounded-2xl border bg-muted/20 p-4 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-xs font-mono font-bold text-muted-foreground bg-muted px-2 py-0.5 rounded-md">
                    Match #{idx + 1} · {duel.match_type || "auto_content_type"}
                  </span>
                  <span
                    className={cn(
                      "text-xs font-bold px-2.5 py-0.5 rounded-full border flex items-center gap-1.5",
                      primaryWins
                        ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border-emerald-500/30"
                        : "bg-amber-500/10 text-amber-700 dark:text-amber-300 border-amber-500/30",
                    )}
                  >
                    🏆 {primaryWins
                      ? (isDe ? "Ihre Hochschule führt" : "Primary Leads")
                      : (isDe ? "Mitbewerber führt" : "Competitor Leads")}
                  </span>
                </div>

                <div className="grid gap-3 md:grid-cols-2">
                  {/* Primary page */}
                  <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/[0.04] p-3.5 space-y-2 flex flex-col justify-between">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-[11px] font-bold text-emerald-700 dark:text-emerald-300 uppercase tracking-wide truncate">
                        ⭐ {primaryUni?.name || "Hauptinstitution"}
                      </span>
                      <span className="font-mono font-bold text-sm text-foreground shrink-0">
                        {primaryScore} <span className="text-xs font-normal text-muted-foreground">/ 100</span>
                      </span>
                    </div>

                    {duel.primary_page?.title && (
                      <p className="text-xs font-medium text-foreground line-clamp-1">
                        {duel.primary_page.title}
                      </p>
                    )}

                    <a
                      href={duel.primary_page?.url || "#"}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1.5 text-xs font-medium text-foreground hover:text-primary transition group truncate"
                    >
                      <span className="truncate">{duel.primary_page?.url || "N/A"}</span>
                      <ExternalLink size={12} className="shrink-0 text-muted-foreground group-hover:text-primary" />
                    </a>
                  </div>

                  {/* Competitor page */}
                  <div className="rounded-xl border bg-card p-3.5 space-y-2 flex flex-col justify-between">
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-[11px] font-bold text-muted-foreground uppercase tracking-wide truncate">
                        {competitorUni?.name || "Mitbewerber"}
                      </span>
                      <span className="font-mono font-bold text-sm text-foreground shrink-0">
                        {competitorScore} <span className="text-xs font-normal text-muted-foreground">/ 100</span>
                      </span>
                    </div>

                    {duel.competitor_page?.title && (
                      <p className="text-xs font-medium text-foreground line-clamp-1">
                        {duel.competitor_page.title}
                      </p>
                    )}

                    <a
                      href={duel.competitor_page?.url || "#"}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1.5 text-xs font-medium text-foreground hover:text-primary transition group truncate"
                    >
                      <span className="truncate">{duel.competitor_page?.url || "N/A"}</span>
                      <ExternalLink size={12} className="shrink-0 text-muted-foreground group-hover:text-primary" />
                    </a>
                  </div>
                </div>

                {duel.notes && duel.notes.length > 5 && (
                  <div className="rounded-lg bg-muted/40 px-3 py-1.5 text-[11px] text-muted-foreground flex items-center gap-2">
                    <span className="font-semibold text-foreground shrink-0">GEO-Notiz:</span>
                    <span className="truncate">{duel.notes}</span>
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>
    </section>
  );
}
