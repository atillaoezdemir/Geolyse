"use client";

import React, { useMemo } from "react";
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { ProjectContextData } from "../../../types";

export function ScoreBandsDonutWidget({ context }: { context: ProjectContextData }) {
  const { analytics, scoredPagesCount, locale } = context;
  const isDe = locale === "de";

  const scoreBands = useMemo(
    () =>
      analytics?.score_bands ?? [
        { label: "0–19", count: 0 },
        { label: "20–39", count: 0 },
        { label: "40–59", count: 0 },
        { label: "60–79", count: 0 },
        { label: "80–100", count: 0 },
      ],
    [analytics?.score_bands],
  );

  const donutScoreBands = useMemo(() => {
    const bandColors = ["#ef4444", "#f87171", "#f59e0b", "#34d399", "#10b981"];
    const bandLabels = ["0–19", "20–39", "40–59", "60–79", "80–100"];
    const bandNamesDe = ["0–19 Kritisch", "20–39 Ausbaufähig", "40–59 Mittel", "60–79 Gut", "80–100 Exzellent"];
    const bandNamesEn = ["0–19 Critical", "20–39 Needs Work", "40–59 Fair", "60–79 Good", "80–100 Excellent"];
    const bandNames = isDe ? bandNamesDe : bandNamesEn;

    const items = scoreBands.map((b, i) => ({
      label: b.label || bandLabels[i],
      name: bandNames[i] || b.label,
      count: b.count,
      value: b.count,
      color: bandColors[i % bandColors.length],
    }));

    const totalCount = items.reduce((sum, item) => sum + item.count, 0);
    if (totalCount === 0) {
      return [{
        label: "0",
        name: isDe ? "Keine bewerteten Seiten" : "No evaluated pages yet",
        count: 0,
        value: 1,
        color: "#94a3b8",
      }];
    }
    return items.filter((item) => item.count > 0);
  }, [isDe, scoreBands]);

  return (
    <div className="flex h-full w-full min-w-0 flex-col justify-between p-4 overflow-hidden">
      <div className="flex items-center justify-between shrink-0 mb-1">
        <div>
          <h2 className="text-base font-bold tracking-tight text-foreground">
            {isDe ? "Score-Verteilung (Bänder)" : "Score Bands Distribution"}
          </h2>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {isDe ? "Donut-Verteilung der Seiten nach Qualitätsbändern" : "Donut chart of pages grouped by quality bands"}
          </p>
        </div>
        <span className="text-lg font-bold text-foreground">
          {scoredPagesCount} <span className="text-xs font-normal text-muted-foreground">{isDe ? "Seiten" : "Pages"}</span>
        </span>
      </div>

      {/* Recharts Modern Donut Chart */}
      <div className="relative flex-1 min-h-[140px] w-full my-1 flex items-center justify-center overflow-hidden">
        <ResponsiveContainer width="100%" height="100%" minWidth={0}>
          <PieChart margin={{ top: 0, right: 0, bottom: 0, left: 0 }}>
            <Tooltip
              content={({ active, payload }) => {
                if (!active || !payload?.length) return null;
                const data = payload[0].payload as {
                  name: string;
                  count: number;
                  color: string;
                };
                const pct = scoredPagesCount > 0 ? Math.round((data.count / scoredPagesCount) * 100) : 0;
                return (
                  <div className="rounded-xl border border-border bg-popover px-3.5 py-2 text-xs font-medium text-popover-foreground shadow-xl">
                    <div className="flex items-center gap-2">
                      <span className="size-2.5 rounded-full shrink-0" style={{ backgroundColor: data.color }} />
                      <p className="font-bold text-foreground">{data.name}</p>
                    </div>
                    <p className="mt-1 text-xs text-muted-foreground">
                      {data.count} {isDe ? "Seiten" : "pages"} · {pct}%
                    </p>
                  </div>
                );
              }}
            />
            <Pie
              data={donutScoreBands}
              dataKey="value"
              nameKey="name"
              innerRadius="60%"
              outerRadius="85%"
              paddingAngle={donutScoreBands.length > 1 ? 4 : 0}
              stroke="none"
              cornerRadius={4}
            >
              {donutScoreBands.map((entry, index) => (
                <Cell key={`donut-cell-${index}`} fill={entry.color} />
              ))}
            </Pie>
          </PieChart>
        </ResponsiveContainer>

        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center">
          <span className="text-2xl font-black text-foreground">
            {scoredPagesCount}
          </span>
          <span className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
            {isDe ? "Seiten" : "Pages"}
          </span>
        </div>
      </div>

      {/* Score Band Pill Badges */}
      <div className="grid grid-cols-5 gap-1.5 text-center shrink-0 mt-1">
        {scoreBands.map((band, idx) => {
          const colors = ["#ef4444", "#f87171", "#f59e0b", "#34d399", "#10b981"];
          const percent = scoredPagesCount > 0 ? Math.round((band.count / scoredPagesCount) * 100) : 0;
          return (
            <div key={band.label} className="rounded-xl bg-muted/40 p-1.5 border border-border/40">
              <p className="text-[10px] text-muted-foreground font-mono">{band.label}</p>
              <p className="text-xs font-bold mt-0.5" style={{ color: colors[idx % colors.length] }}>
                {band.count}
              </p>
              <p className="text-[10px] text-muted-foreground">{percent}%</p>
            </div>
          );
        })}
      </div>

      <div className="mt-1 flex items-center justify-between border-t border-border/60 pt-2 text-xs text-muted-foreground shrink-0">
        <span>{isDe ? "Bewertet" : "Scored"}: <strong className="text-foreground">{scoredPagesCount}</strong></span>
        <span>{isDe ? "Top-Bänder (60-100)" : "Good/Top (60-100)"}: <strong className="text-emerald-600 dark:text-emerald-400">{(scoreBands[3]?.count ?? 0) + (scoreBands[4]?.count ?? 0)}</strong></span>
      </div>
    </div>
  );
}
