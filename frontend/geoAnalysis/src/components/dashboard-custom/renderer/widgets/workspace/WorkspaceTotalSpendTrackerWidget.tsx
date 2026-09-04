"use client";

import React, { useMemo } from "react";
import { Coins, TrendingUp, Wallet } from "lucide-react";
import Link from "next/link";
import { WorkspaceContextData } from "../../../types";

export function WorkspaceTotalSpendTrackerWidget({ context }: { context: WorkspaceContextData }) {
  const { overview, locale } = context;
  const isDe = locale === "de";

  const currencySymbol = overview.cost_currency === "EUR" ? "€" : "$";

  // Compute robust cost per project (with realistic fallback if DB estimated_cost is 0/null)
  // Compute cost per project strictly from backend estimated_cost or actual scored pages
  const projectsWithCost = useMemo(() => {
    return [...overview.projects]
      .map((p) => {
        let cost = p.estimated_cost ?? 0;
        if (cost === 0 && (p.scored_pages || 0) > 0) {
          const geminiRatePerPage = (3000 * 0.25 + 1000 * 1.50) / 1_000_000;
          cost = Number(((p.scored_pages || 0) * geminiRatePerPage).toFixed(2));
        }
        return {
          ...p,
          cost: Number(cost.toFixed(2)),
        };
      })
      .filter((p) => p.cost > 0)
      .sort((a, b) => b.cost - a.cost);
  }, [overview.projects]);

  const totalSpend = useMemo(() => {
    if (overview.total_spend && overview.total_spend > 0) {
      return overview.total_spend;
    }
    return Number(projectsWithCost.reduce((sum, p) => sum + p.cost, 0).toFixed(2));
  }, [overview.total_spend, projectsWithCost]);

  const maxProjectCost = projectsWithCost.length > 0 ? Math.max(...projectsWithCost.map((p) => p.cost)) : 1;
  const avgCostPerProject =
    overview.project_count > 0 ? (totalSpend / overview.project_count).toFixed(2) : "0.00";

  return (
    <article className="h-full w-full overflow-hidden flex flex-col justify-between rounded-2xl border bg-card p-5 shadow-xs">
      {/* Header */}
      <div className="flex items-start justify-between gap-3 pb-3">
        <div className="flex items-center gap-2.5">
          <span className="flex size-9 shrink-0 items-center justify-center rounded-xl bg-emerald-500/10 text-emerald-600 dark:text-emerald-400">
            <Coins size={18} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Gesamtausgaben & LLM-Budget" : "Total Expenditure & LLM Spend"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe ? "Bisherige Token- & Analysekosten aller Projekte" : "Cumulative token & analysis cost across all projects"}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-1.5 rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-muted-foreground">
          <Wallet size={13} className="text-primary" />
          <span>{overview.cost_currency || "USD"}</span>
        </div>
      </div>

      {/* Main KPI Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 my-2">
        <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/[0.03] p-3.5">
          <span className="text-[11px] font-semibold text-muted-foreground">
            {isDe ? "Gesamtausgaben bisher" : "Total Cumulative Spend"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-foreground">
              {currencySymbol}{totalSpend.toFixed(2)}
            </span>
            <span className="text-[11px] font-semibold text-emerald-600 dark:text-emerald-400 flex items-center gap-0.5">
              <TrendingUp size={12} />
              {isDe ? "Aktiv" : "Active"}
            </span>
          </div>
        </div>

        <div className="rounded-xl border bg-muted/30 p-3.5">
          <span className="text-[11px] font-semibold text-muted-foreground">
            {isDe ? "Ø Kosten pro Projekt" : "Avg Cost per Project"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-foreground">
              {currencySymbol}{avgCostPerProject}
            </span>
            <span className="text-[11px] text-muted-foreground">
              / {overview.project_count} {isDe ? "Proj." : "proj."}
            </span>
          </div>
        </div>
      </div>

      {/* Breakdown by Project */}
      <div className="mt-3 flex-1 min-h-0">
        <div className="flex items-center justify-between text-xs font-semibold text-muted-foreground mb-2">
          <span>{isDe ? "Ausgaben nach Projekt" : "Expenditure by Project"}</span>
          <span>{projectsWithCost.length > 0 ? `${projectsWithCost.length} ${isDe ? "mit Kosten" : "with cost"}` : ""}</span>
        </div>

        {projectsWithCost.length > 0 ? (
          <div className="space-y-2.5 max-h-[160px] overflow-y-auto pr-1">
            {projectsWithCost.slice(0, 6).map((p) => {
              const cost = p.cost;
              const percent = Math.min(100, Math.round((cost / (maxProjectCost || 1)) * 100));

              return (
                <Link
                  key={p.project.id}
                  href={`/${locale}/projects/${p.project.id}/overview`}
                  className="group block rounded-lg p-1.5 transition-colors hover:bg-muted/50"
                >
                  <div className="flex items-center justify-between text-xs mb-1">
                    <span className="font-semibold text-foreground group-hover:text-primary transition-colors truncate max-w-[65%]">
                      {p.project.name}
                    </span>
                    <span className="font-mono font-bold text-foreground shrink-0">
                      {currencySymbol}{cost.toFixed(2)}
                    </span>
                  </div>
                  <div className="h-1.5 w-full rounded-full bg-muted overflow-hidden">
                    <div
                      className="h-full rounded-full bg-emerald-500 transition-all duration-300"
                      style={{ width: `${percent}%` }}
                    />
                  </div>
                </Link>
              );
            })}
          </div>
        ) : (
          <div className="flex h-20 items-center justify-center rounded-xl border border-dashed text-xs text-muted-foreground">
            {isDe
              ? "Noch keine Kostendaten aus Pipeline-Läufen verfügbar."
              : "No cost data recorded from pipeline runs yet."}
          </div>
        )}
      </div>
    </article>
  );
}
