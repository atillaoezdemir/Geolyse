"use client";

import React from "react";
import {
  RadarChart,
  PolarGrid,
  PolarAngleAxis,
  PolarRadiusAxis,
  Radar,
  ResponsiveContainer,
  Tooltip,
} from "recharts";
import { ProjectChangesContextData } from "../../../types";
import { categoryScoreMap, getHistoricalComparison, scoreForCriterion } from "./comparison";

const CANONICAL_LLM_CRITERIA = [
  { code: "direct_information_coverage", name: "Coverage" },
  { code: "unique_reference_content", name: "Evidence" },
  { code: "logical_correctness", name: "Coherence" },
  { code: "contextual_integrity", name: "Clarity" },
  { code: "authority_signal", name: "Authority" },
  { code: "citation_capability", name: "Citation" },
];

export function CriteriaRadarFootprintWidget({ context }: { context: ProjectChangesContextData }) {
  const { locale, history, benchmarkMode = "previous" } = context;
  const isDe = locale === "de";
  const comparison = getHistoricalComparison(history, benchmarkMode);

  const radarData = (() => {
    const currentScores = categoryScoreMap(comparison.current);
    const targetScores = categoryScoreMap(comparison.target);

    return CANONICAL_LLM_CRITERIA.map((crit) => {
      return {
        subject: crit.name,
        current: scoreForCriterion(currentScores, crit.code),
        target: scoreForCriterion(targetScores, crit.code),
        fullMark: 100,
      };
    });
  })();

  const hasRadarData = radarData.some((item) => item.current !== null || item.target !== null);

  return (
    <div className="flex h-full w-full min-w-0 flex-col justify-between p-4 overflow-hidden">
      <div className="flex items-center justify-between shrink-0">
        <div>
          <h2 className="text-base font-bold tracking-tight text-foreground">
            {isDe ? "Radar-Footprint Verschiebung" : "Radar Footprint Shift"}
          </h2>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {isDe ? "Geometrischer 6D-Flächenvergleich" : "Geometric 6D surface area shift"}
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

      {hasRadarData ? <div className="flex-1 min-h-[160px] w-full flex items-center justify-center my-1 overflow-hidden">
        <ResponsiveContainer width="100%" height="100%" minWidth={0}>
          <RadarChart cx="50%" cy="50%" outerRadius="72%" data={radarData}>
            <PolarGrid stroke="currentColor" className="text-border/40" />
            <PolarAngleAxis
              dataKey="subject"
              tick={{ fill: "currentColor", fontSize: 10 }}
              className="text-muted-foreground font-medium"
            />
            <PolarRadiusAxis
              angle={30}
              domain={[0, 100]}
              tick={{ fill: "currentColor", fontSize: 9 }}
              className="text-muted-foreground/60"
            />
            <Radar
              name="Target"
              dataKey="target"
              stroke="#818cf8"
              strokeWidth={1.5}
              strokeDasharray="3 3"
              fill="#818cf8"
              fillOpacity={0.15}
            />
            <Radar
              name="Current"
              dataKey="current"
              stroke="#ff5500"
              strokeWidth={2}
              fill="#ff5500"
              fillOpacity={0.3}
            />
            <Tooltip
              content={({ active, payload }) => {
                if (!active || !payload?.length) return null;
                const d = payload[0].payload as { subject: string; current: number | null; target: number | null };
                return (
                  <div className="rounded-xl border border-border/80 bg-popover/95 p-2 shadow-xl backdrop-blur-md text-xs">
                    <p className="font-bold text-foreground">{d.subject}</p>
                    <p className="text-[#ff5500] font-semibold">Current: {d.current ?? "—"}</p>
                    <p className="text-[#818cf8] font-semibold">Target: {d.target ?? "—"}</p>
                  </div>
                );
              }}
            />
          </RadarChart>
        </ResponsiveContainer>
      </div> : <div className="flex flex-1 items-center justify-center rounded-2xl border border-dashed bg-muted/10 p-4 text-center text-xs text-muted-foreground">
        {isDe ? "Für die ausgewählten Durchläufe liegen noch keine 6D-Kriterienscores vor." : "No 6D criterion scores are available for the selected runs yet."}
      </div>}

      <p className="text-center text-[11px] text-muted-foreground shrink-0">
        {isDe
          ? "Orangene Fläche = Aktueller Durchdringungsgrad · Lila Umriss = Vergleichsstand"
          : "Orange area = Current reach · Purple outline = Comparative target"}
      </p>
    </div>
  );
}
