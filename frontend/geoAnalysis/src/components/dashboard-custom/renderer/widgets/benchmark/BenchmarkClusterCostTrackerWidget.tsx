"use client";

import React, { useMemo } from "react";
import Link from "next/link";
import { Coins, Wallet } from "lucide-react";
import { BenchmarkContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function BenchmarkClusterCostTrackerWidget({ context }: { context: BenchmarkContextData }) {
  const { analytics, locale } = context;
  const isDe = locale === "de";

  // Compute cost for every single member in the cluster
  const membersWithCost = useMemo(() => {
    return analytics.leaderboard.map((m) => {
      const cost = m.estimated_cost ?? 0;
      return {
        ...m,
        cost: Number(cost.toFixed(2)),
      };
    }).sort((a, b) => b.cost - a.cost);
  }, [analytics.leaderboard]);

  const totalClusterSpend = useMemo(() => {
    return Number(membersWithCost.reduce((sum, m) => sum + m.cost, 0).toFixed(2));
  }, [membersWithCost]);

  const maxCost = membersWithCost.length > 0 ? Math.max(...membersWithCost.map((m) => m.cost)) : 1;
  const avgCost = membersWithCost.length > 0 ? (totalClusterSpend / membersWithCost.length).toFixed(2) : "0.00";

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
              {isDe ? "Cluster-Gesamtausgaben & Projekt-Kosten" : "Cluster Total Spend & Member Breakdown"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "LLM-Analyse- und Token-Kosten aller Universitäten in diesem Cluster"
                : "LLM analysis and token cost across all universities in this benchmark"}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-1.5 rounded-lg border bg-muted/40 px-2.5 py-1 text-xs font-semibold text-muted-foreground">
          <Wallet size={13} className="text-emerald-500" />
          <span>USD</span>
        </div>
      </div>

      {/* Main KPI Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 my-2">
        <div className="rounded-xl border border-emerald-500/20 bg-emerald-500/[0.03] p-3">
          <span className="text-[11px] font-semibold text-muted-foreground">
            {isDe ? "Gesamtes Cluster-Budget" : "Total Cluster Investment"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-foreground font-mono">
              ${totalClusterSpend.toFixed(2)}
            </span>
            <span className="text-[11px] font-semibold text-emerald-600 dark:text-emerald-400">
              ({membersWithCost.length} {isDe ? "Projekte" : "projects"})
            </span>
          </div>
        </div>

        <div className="rounded-xl border bg-muted/20 p-3">
          <span className="text-[11px] font-semibold text-muted-foreground">
            {isDe ? "Ø Kosten pro Hochschule" : "Avg Cost per Institution"}
          </span>
          <div className="mt-1 flex items-baseline gap-1.5">
            <span className="text-2xl font-black tracking-tight text-foreground font-mono">
              ${avgCost}
            </span>
            <span className="text-[11px] text-muted-foreground">
              / {isDe ? "Institution" : "institution"}
            </span>
          </div>
        </div>
      </div>

      {/* Complete Members List */}
      <div className="mt-2 flex-1 min-h-0 overflow-y-auto space-y-2 pr-1">
        <div className="flex items-center justify-between text-[11px] font-semibold text-muted-foreground px-1 mb-1">
          <span>{isDe ? "Alle Cluster-Mitglieder" : "All Cluster Members"}</span>
          <span>{membersWithCost.length} {isDe ? "Hochschulen" : "Universities"}</span>
        </div>

        {membersWithCost.map((member) => {
          const isPrimary = member.role === "primary";
          const percent = Math.min(100, Math.round((member.cost / (maxCost || 1)) * 100));

          return (
            <Link
              key={member.project_id}
              href={`/${locale}/projects/${member.project_id}/overview`}
              className="group flex flex-col gap-1.5 rounded-xl border border-muted/60 bg-muted/[0.03] p-3 transition-colors hover:border-primary/40 hover:bg-muted/20"
            >
              <div className="flex items-center justify-between text-xs">
                <div className="flex items-center gap-2 min-w-0 max-w-[70%]">
                  <span className="font-bold text-foreground group-hover:text-primary transition-colors truncate">
                    {member.name}
                  </span>
                  <span
                    className={cn(
                      "rounded-md px-1.5 py-0.2 text-[9px] font-semibold uppercase shrink-0",
                      isPrimary
                        ? "bg-primary/10 text-primary border border-primary/20"
                        : "bg-muted text-muted-foreground border border-border/50",
                    )}
                  >
                    {isPrimary ? (isDe ? "Eigene" : "Primary") : (isDe ? "Wettbewerber" : "Competitor")}
                  </span>
                </div>

                <div className="flex items-center gap-2 font-mono shrink-0">
                  <span className="text-[11px] text-muted-foreground">
                    {member.total_pages} {isDe ? "Seiten" : "URLs"}
                  </span>
                  <strong className="text-foreground text-sm">
                    ${member.cost.toFixed(2)}
                  </strong>
                </div>
              </div>

              {/* Cost bar */}
              <div className="h-1.5 w-full rounded-full bg-muted overflow-hidden">
                <div
                  className={cn(
                    "h-full rounded-full transition-all duration-300",
                    isPrimary ? "bg-primary" : "bg-emerald-500",
                  )}
                  style={{ width: `${percent}%` }}
                />
              </div>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
