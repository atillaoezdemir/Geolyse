"use client";

import React from "react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { ProjectChangesContextData } from "../../../types";
import { cn } from "@/lib/utils";
import { categoryScoreMap, getHistoricalComparison, scoreForCriterion } from "./comparison";

const CANONICAL_LLM_CRITERIA = [
  { code: "direct_information_coverage", name: "Direct Information Coverage" },
  { code: "unique_reference_content", name: "Unique Reference Content" },
  { code: "logical_correctness", name: "Logical Correctness & Structure" },
  { code: "contextual_integrity", name: "Contextual Integrity & Tone" },
  { code: "authority_signal", name: "Authority Signals & Expert Voice" },
  { code: "citation_capability", name: "Citation & Verification Capability" },
];

export function CriteriaDiffChartWidget({ context }: { context: ProjectChangesContextData }) {
  const { locale, history, benchmarkMode = "previous" } = context;
  const isDe = locale === "de";
  const comparison = getHistoricalComparison(history, benchmarkMode);

  const criteriaComparisonData = (() => {
    const shortNames: Record<string, string> = {
      direct_information_coverage: "Coverage",
      unique_reference_content: "Evidence",
      logical_correctness: "Coherence",
      contextual_integrity: "Clarity",
      authority_signal: "Authority",
      citation_capability: "Citation",
    };

    const currentScores = categoryScoreMap(comparison.current);
    const targetScores = categoryScoreMap(comparison.target);

    return CANONICAL_LLM_CRITERIA.map((crit) => {
      const current = scoreForCriterion(currentScores, crit.code);
      const target = scoreForCriterion(targetScores, crit.code);
      const delta = current !== null && target !== null ? current - target : null;

      return {
        code: crit.code,
        shortName: shortNames[crit.code] || crit.name.split(" ")[0],
        name: crit.name,
        current,
        target,
        delta,
        fullMark: 100,
      };
    });
  })();

  const hasComparableCriteria = criteriaComparisonData.some(
    (criterion) => criterion.current !== null || criterion.target !== null,
  );

  return (
    <div className="flex h-full w-full min-w-0 flex-col justify-between p-4 overflow-hidden">
      <div className="flex items-center justify-between shrink-0 mb-1">
        <div>
          <h2 className="text-base font-bold tracking-tight text-foreground">
            {isDe ? "6-Dimensionen Kriterienvergleich" : "6-Dimension LLM Criteria Differential"}
          </h2>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {benchmarkMode === "all"
              ? (isDe ? "Aktuell vs. erster Durchlauf · Verlauf in der Zeitachse" : "Current vs first run · full history in the timeline")
              : benchmarkMode === "baseline"
                ? (isDe ? "Aktuell vs. Baseline-Analyse" : "Current Run vs Initial Baseline")
                : (isDe ? "Aktuell vs. Vorherige Analyse" : "Current Run vs Previous Run")}
          </p>
        </div>
        <div className="flex items-center gap-2.5 text-xs font-semibold shrink-0">
          <span className="flex items-center gap-1 text-[#ff5500]">
            <span className="size-2 rounded-full bg-[#ff5500]" />
            {isDe ? "Aktuell" : "Current"}
          </span>
          <span className="flex items-center gap-1 text-[#818cf8]">
            <span className="h-0.5 w-2 border-t-2 border-dashed border-[#818cf8]" />
            {benchmarkMode === "previous" ? (isDe ? "Vorher" : "Previous") : "Baseline"}
          </span>
        </div>
      </div>

      {/* Recharts Differential Area Chart */}
      {hasComparableCriteria ? <div className="flex-1 min-h-[140px] w-full my-1">
        <ResponsiveContainer width="100%" height="100%" minWidth={0}>
          <AreaChart
            data={criteriaComparisonData}
            margin={{ top: 8, right: 10, left: -22, bottom: 0 }}
          >
            <defs>
              <linearGradient id="diffCurrGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#ff5500" stopOpacity={0.3} />
                <stop offset="95%" stopColor="#ff5500" stopOpacity={0.0} />
              </linearGradient>
              <linearGradient id="diffPrevGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#818cf8" stopOpacity={0.15} />
                <stop offset="95%" stopColor="#818cf8" stopOpacity={0.0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-border/40" />
            <XAxis
              dataKey="shortName"
              padding={{ left: 16, right: 16 }}
              tick={{ fill: "currentColor", fontSize: 10 }}
              className="text-muted-foreground font-medium"
              axisLine={false}
              tickLine={false}
              height={22}
              interval={0}
            />
            <YAxis
              domain={[0, 100]}
              ticks={[0, 25, 50, 75, 100]}
              tick={{ fill: "currentColor", fontSize: 10 }}
              className="text-muted-foreground"
              axisLine={false}
              tickLine={false}
              width={30}
            />
            <Tooltip
              content={({ active, payload }) => {
                if (!active || !payload?.length) return null;
                const data = payload[0].payload as {
                  name: string;
                  current: number | null;
                  target: number | null;
                  delta: number | null;
                };
                return (
                  <div className="rounded-xl border border-border/80 bg-popover/95 p-2.5 shadow-xl backdrop-blur-md">
                    <p className="font-bold text-xs text-foreground">{data.name}</p>
                    <div className="mt-1 flex items-center gap-3 text-xs">
                      <span className="text-[#ff5500] font-semibold">
                        Current: {data.current ?? "—"}
                      </span>
                      <span className="text-[#818cf8] font-semibold">
                        Target: {data.target ?? "—"}
                      </span>
                      <span
                        className={cn(
                          "font-bold",
                          data.delta !== null && data.delta > 0
                            ? "text-emerald-500"
                            : data.delta !== null && data.delta < 0
                              ? "text-rose-500"
                              : "text-muted-foreground",
                        )}
                      >
                        {data.delta === null ? "—" : data.delta > 0 ? `+${data.delta}` : data.delta}
                      </span>
                    </div>
                  </div>
                );
              }}
            />
            <Area
              type="monotone"
              dataKey="target"
              stroke="#818cf8"
              strokeWidth={1.5}
              strokeDasharray="4 4"
              fillOpacity={1}
              fill="url(#diffPrevGradient)"
            />
            <Area
              type="monotone"
              dataKey="current"
              stroke="#ff5500"
              strokeWidth={2.5}
              fillOpacity={1}
              fill="url(#diffCurrGradient)"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div> : <div className="flex flex-1 items-center justify-center rounded-2xl border border-dashed bg-muted/10 p-4 text-center text-xs text-muted-foreground">
        {isDe ? "Für die ausgewählten Durchläufe liegen noch keine 6D-Kriterienscores vor." : "No 6D criterion scores are available for the selected runs yet."}
      </div>}

      {/* Delta Grid Chips */}
      <div className="mt-1 grid grid-cols-3 sm:grid-cols-6 gap-1.5 border-t border-border/60 pt-2 shrink-0">
        {criteriaComparisonData.map((crit) => (
          <div
            key={crit.code}
            className="flex flex-col rounded-xl bg-muted/30 p-1.5 text-center overflow-hidden"
          >
            <span className="truncate text-[10px] font-medium text-muted-foreground">
              {crit.shortName}
            </span>
            <div className="mt-0.5 flex items-center justify-center gap-1">
              <span className="font-bold text-xs text-foreground">{crit.current ?? "—"}</span>
              <span
                className={cn(
                  "text-[10px] font-bold",
                  crit.delta !== null && crit.delta > 0
                    ? "text-emerald-600 dark:text-emerald-400"
                    : crit.delta !== null && crit.delta < 0
                      ? "text-rose-600 dark:text-rose-400"
                      : "text-muted-foreground",
                )}
              >
                  {crit.delta === null ? "—" : crit.delta > 0 ? `+${crit.delta}` : crit.delta === 0 ? "±0" : crit.delta}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
