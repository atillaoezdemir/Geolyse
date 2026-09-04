"use client";

import React from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { ProjectChangesContextData } from "../../../types";
import { cn } from "@/lib/utils";
import { categoryScoreMap, getHistoricalComparison } from "./comparison";

export function CategoryProgressionWidget({ context }: { context: ProjectChangesContextData }) {
  const { locale, history, benchmarkMode = "previous" } = context;
  const isDe = locale === "de";
  const comparison = getHistoricalComparison(history, benchmarkMode);

  const categoryComparisonData = (() => {
    const currentScores = categoryScoreMap(comparison.current);
    const targetScores = categoryScoreMap(comparison.target);
    const categoryNames = new Map(
      [...(comparison.current?.categories ?? []), ...(comparison.target?.categories ?? [])]
        .map((category) => [category.code.toLowerCase(), category.name]),
    );

    const entries = [...new Set([...currentScores.keys(), ...targetScores.keys()])]
      .filter((code) => categoryNames.has(code))
      .map((code) => {
      const current = currentScores.get(code) ?? null;
      const target = targetScores.get(code) ?? null;
      const delta = current !== null && target !== null ? current - target : null;
      const fullName = categoryNames.get(code) || code;

      return {
        category: fullName.length > 12 ? `${fullName.substring(0, 10)}…` : fullName,
        fullName,
        current,
        target,
        delta,
      };
    });

    return entries.slice(0, 5);
  })();

  return (
    <div className="flex h-full w-full min-w-0 flex-col justify-between p-4 overflow-hidden">
      <div className="flex items-center justify-between shrink-0 mb-1">
        <div>
          <h2 className="text-base font-bold tracking-tight text-foreground">
            {isDe ? "Kriterien-Score-Entwicklung" : "Criteria Score Progression"}
          </h2>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {isDe ? "Historische Kriterienwerte des gewählten Vergleichs" : "Historical criterion values for the selected comparison"}
          </p>
        </div>
        <div className="flex items-center gap-2.5 text-xs font-semibold shrink-0">
          <span className="flex items-center gap-1 text-[#ff5500]">
            <span className="size-2 rounded-full bg-[#ff5500]" />
            {isDe ? "Aktuell" : "Current"}
          </span>
          <span className="flex items-center gap-1 text-[#818cf8]">
            <span className="size-2 rounded-full bg-[#818cf8]" />
            {benchmarkMode === "previous" ? (isDe ? "Vorher" : "Previous") : "Baseline"}
          </span>
        </div>
      </div>

      <div className="flex-1 min-h-[140px] w-full my-1">
        <ResponsiveContainer width="100%" height="100%" minWidth={0}>
          <BarChart
            data={categoryComparisonData}
            margin={{ top: 8, right: 10, left: -22, bottom: 0 }}
            barGap={4}
          >
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-border/40" />
            <XAxis
              dataKey="category"
              tick={{ fill: "currentColor", fontSize: 10 }}
              className="text-muted-foreground font-medium"
              axisLine={false}
              tickLine={false}
              height={22}
              interval={0}
            />
            <YAxis
              domain={[0, 100]}
              tick={{ fill: "currentColor", fontSize: 10 }}
              className="text-muted-foreground"
              axisLine={false}
              tickLine={false}
              width={30}
            />
            <Tooltip
              content={({ active, payload }) => {
                if (!active || !payload?.length) return null;
                const d = payload[0].payload as { fullName: string; current: number | null; target: number | null; delta: number | null };
                return (
                  <div className="rounded-xl border border-border/80 bg-popover/95 p-2.5 shadow-xl backdrop-blur-md text-xs">
                    <p className="font-bold text-foreground">{d.fullName}</p>
                    <div className="mt-1 flex items-center gap-3">
                      <span className="text-[#ff5500] font-semibold">Current: {d.current ?? "—"}</span>
                      <span className="text-[#818cf8] font-semibold">Target: {d.target ?? "—"}</span>
                      <span className={cn("font-bold", d.delta !== null && d.delta > 0 ? "text-emerald-500" : d.delta !== null && d.delta < 0 ? "text-rose-500" : "text-muted-foreground")}>
                        {d.delta === null ? "—" : d.delta > 0 ? `+${d.delta}` : d.delta}
                      </span>
                    </div>
                  </div>
                );
              }}
            />
            <Bar dataKey="target" fill="#818cf8" radius={[4, 4, 0, 0]} maxBarSize={28} />
            <Bar dataKey="current" fill="#ff5500" radius={[4, 4, 0, 0]} maxBarSize={28} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="mt-1 grid grid-cols-2 sm:grid-cols-5 gap-1.5 border-t border-border/60 pt-2 shrink-0">
        {categoryComparisonData.map((item) => (
          <div key={item.fullName} className="flex flex-col rounded-xl bg-muted/30 p-1.5 text-center overflow-hidden">
            <span className="truncate text-[10px] text-muted-foreground">{item.category}</span>
            <div className="flex items-center justify-center gap-1 font-bold text-xs">
              <span>{item.current ?? "—"}</span>
              <span
                className={cn(
                  "text-[10px]",
                  item.delta !== null && item.delta > 0 ? "text-emerald-500" : item.delta !== null && item.delta < 0 ? "text-rose-500" : "text-muted-foreground",
                )}
              >
                {item.delta === null ? "—" : item.delta > 0 ? `+${item.delta}` : item.delta === 0 ? "±0" : item.delta}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
