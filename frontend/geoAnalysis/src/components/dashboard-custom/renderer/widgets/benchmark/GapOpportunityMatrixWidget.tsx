"use client";

import React from "react";
import { BarChart3 } from "lucide-react";
import { BenchmarkContextData } from "../../../types";

const PALETTE = [
  { stroke: "#10b981", name: "emerald" },
  { stroke: "#3b82f6", name: "blue" },
  { stroke: "#f59e0b", name: "amber" },
  { stroke: "#8b5cf6", name: "purple" },
];

export function GapOpportunityMatrixWidget({ context }: { context: BenchmarkContextData }) {
  const { analytics, locale } = context;
  const isDe = locale === "de";

  const leaderboard = analytics.leaderboard || [];
  const categories = analytics.category_benchmarks || [];
  const populatedCategories = categories.filter((category) =>
    leaderboard.some((project) => (category.project_scores[project.project_id]?.count ?? 0) > 0),
  );

  return (
    <section className="flex h-full w-full min-h-0 flex-col gap-3 overflow-hidden rounded-3xl border bg-card p-5 shadow-xs">
      <div className="shrink-0">
        <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
          <BarChart3 size={16} className="text-primary shrink-0" />
          <span>{isDe ? "Inhaltskategorien im Vergleich" : "Content Category Benchmarks"}</span>
        </h2>
      </div>

      {/* Category List with Scroll */}
      <div className="min-h-0 flex-1 overflow-y-auto pr-1">
        {populatedCategories.length === 0 ? (
          <div className="flex h-full min-h-[180px] flex-col items-center justify-center rounded-2xl border border-dashed bg-muted/10 p-6 text-center">
            <p className="text-sm font-semibold text-foreground">
              {isDe ? "Noch keine bewerteten Seiten" : "No evaluated pages yet"}
            </p>
            <p className="mt-1 max-w-sm text-xs leading-relaxed text-muted-foreground">
              {isDe
                ? "Nach Abschluss einer Seitenanalyse erscheinen die Kategorien und ihre Scores hier."
                : "Category coverage and scores appear here after a page analysis has completed."}
            </p>
          </div>
        ) : (
          <div className="space-y-2">
            {categories.map((cat) => {
          const hasAnyData = leaderboard.some((u) => (cat.project_scores[u.project_id]?.count ?? 0) > 0);
          return (
            <div
              key={cat.category_code}
              className="space-y-2 rounded-xl border bg-muted/20 p-3 transition-[padding] duration-200"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-foreground">{cat.category_name}</span>
                {!hasAnyData ? <span className="text-[10px] text-muted-foreground">{isDe ? "Keine bewerteten Seiten" : "No evaluated pages"}</span> : null}
              </div>

              {/* Horizontal Bar for Each University */}
              <div className="space-y-1.5 pt-0.5">
                {leaderboard.map((u, idx) => {
                  const scoreInfo = cat.project_scores[u.project_id];
                  const score = scoreInfo?.score;
                  const count = scoreInfo?.count ?? 0;
                  const color = PALETTE[idx % PALETTE.length];

                  return (
                    <div key={u.project_id} className="space-y-1">
                      <div className="flex items-center justify-between text-[11px]">
                        <span className="truncate max-w-[170px] text-muted-foreground font-medium">
                          {u.name}
                        </span>
                        {count > 0 && score !== null && score !== undefined ? <span className="font-mono font-bold text-foreground">{score}<span className="text-[10px] text-muted-foreground font-normal"> /100</span></span> : <span className="text-[10px] text-muted-foreground">—</span>}
                      </div>
                      <div className="h-1 w-full rounded-full bg-muted/60 overflow-hidden">
                        {count > 0 && score !== null && score !== undefined ? <div
                          className="h-full rounded-full transition-all duration-500"
                          style={{
                            width: `${Math.min(Math.max(score, 0), 100)}%`,
                            backgroundColor: color.stroke,
                          }}
                        /> : null}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          );
            })}
          </div>
        )}
      </div>
    </section>
  );
}
