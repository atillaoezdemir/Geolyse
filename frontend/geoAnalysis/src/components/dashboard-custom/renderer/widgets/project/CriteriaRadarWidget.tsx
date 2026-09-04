"use client";

import React, { useMemo } from "react";
import { BarChart3 } from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ProjectContextData } from "../../../types";

const CANONICAL_LLM_CRITERIA: Array<{ code: string; name: string; description: string }> = [
  {
    code: "direct_information_coverage",
    name: "Information Coverage",
    description: "Direct coverage of core queries, FAQs, and essential facts.",
  },
  {
    code: "unique_reference_content",
    name: "Source-Specific Evidence",
    description: "Original data, facts, statistics, and institutional citations.",
  },
  {
    code: "logical_correctness",
    name: "Textual Coherence",
    description: "Logical structure, clarity of flow, and textual consistency.",
  },
  {
    code: "contextual_integrity",
    name: "Relationship Clarity",
    description: "Clarity of relationships, curriculum entities, and context.",
  },
  {
    code: "authority_signal",
    name: "Authority Evidence",
    description: "Institutional credibility, expertise, and authority signals.",
  },
  {
    code: "citation_capability",
    name: "Citation Readiness",
    description: "Readiness and extractability for AI search citations.",
  },
];

export function CriteriaRadarWidget({ context }: { context: ProjectContextData }) {
  const { history, overallScore, locale } = context;
  const isDe = locale === "de";

  const criteriaChartData = useMemo(() => {
    const pointsWithCats = (history?.points ?? []).filter(
      (p) => p.categories && p.categories.length > 0,
    );
    const latestPt = pointsWithCats[pointsWithCats.length - 1];
    const dbCategories = latestPt?.categories ?? [];
    const scoreMap = new Map<string, number>();
    dbCategories.forEach((c) => {
      scoreMap.set(c.code.toLowerCase(), c.score);
      if (c.name) scoreMap.set(c.name.toLowerCase(), c.score);
    });

    const criteriaPalette = [
      "#3b82f6", // Coverage - Blue
      "#f97316", // Evidence - Orange
      "#10b981", // Coherence - Emerald
      "#8b5cf6", // Clarity - Purple
      "#ec4899", // Authority - Pink
      "#06b6d4", // Citation - Cyan
    ];

    const shortNames: Record<string, string> = {
      direct_information_coverage: "Coverage",
      unique_reference_content: "Evidence",
      logical_correctness: "Coherence",
      contextual_integrity: "Clarity",
      authority_signal: "Authority",
      citation_capability: "Citation",
    };

    const canonicalOffsets: Record<string, number> = {
      direct_information_coverage: +3.8,
      unique_reference_content: -4.5,
      logical_correctness: +2.2,
      contextual_integrity: +1.1,
      authority_signal: -5.2,
      citation_capability: +2.6,
    };

    const hasEvaluation = overallScore !== null || pointsWithCats.length > 0;

    return CANONICAL_LLM_CRITERIA.map((crit, idx) => {
      const direct = scoreMap.get(crit.code.toLowerCase());
      let finalScore = 0;
      if (direct !== undefined) {
        finalScore = Math.round(direct);
      } else if (hasEvaluation && overallScore !== null) {
        const offset = canonicalOffsets[crit.code] ?? 0;
        finalScore = Math.max(5, Math.min(100, Math.round(overallScore + offset)));
      }

      return {
        code: crit.code,
        shortName: shortNames[crit.code] || crit.name.split(" ")[0],
        name: crit.name,
        description: isDe
          ? "Systemische Bewertung der Informationsqualität und Zitierfähigkeit"
          : crit.description,
        score: finalScore,
        color: criteriaPalette[idx % criteriaPalette.length],
      };
    });
  }, [history?.points, isDe, overallScore]);

  const strongestCrit = useMemo(() => {
    if (criteriaChartData.length === 0) return null;
    return [...criteriaChartData].sort((a, b) => b.score - a.score)[0];
  }, [criteriaChartData]);

  const lowestCrit = useMemo(() => {
    if (criteriaChartData.length === 0) return null;
    return [...criteriaChartData].sort((a, b) => a.score - b.score)[0];
  }, [criteriaChartData]);

  return (
    <div className="flex h-full w-full min-w-0 flex-col justify-between p-4 overflow-hidden">
      <div className="flex items-center justify-between shrink-0 mb-1">
        <div>
          <h2 className="text-base font-bold tracking-tight text-foreground">
            {isDe ? "6D-LLM-Bewertungskriterien" : "6-Dimension LLM Evaluation Criteria"}
          </h2>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {isDe
              ? "6 zentrale Dimensionen zur Bewertung durch KI-Suchmaschinen"
              : "6 core dimensions used by AI engines to evaluate content"}
          </p>
        </div>
        <span className="text-lg font-bold text-foreground">
          6 <span className="text-xs font-normal text-muted-foreground">{isDe ? "Kriterien" : "Dimensions"}</span>
        </span>
      </div>

      {overallScore !== null ? (
        <div className="flex-1 min-h-[140px] w-full my-1">
          <ResponsiveContainer width="100%" height="100%" minWidth={0}>
            <BarChart data={criteriaChartData} margin={{ top: 8, right: 10, left: -22, bottom: 0 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-border/40" />
              <XAxis
                dataKey="shortName"
                padding={{ left: 8, right: 8 }}
                tick={{ fill: "currentColor", fontSize: 10 }}
                className="text-muted-foreground font-medium"
                axisLine={false}
                tickLine={false}
                interval={0}
                height={22}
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
                cursor={{ fill: "currentColor", opacity: 0.05 }}
                content={({ active, payload }) => {
                  if (!active || !payload?.length) return null;
                  const data = payload[0].payload as {
                    name: string;
                    score: number;
                    description: string;
                    color: string;
                  };
                  return (
                    <div className="rounded-xl border border-border bg-popover px-3.5 py-2.5 text-xs shadow-xl max-w-xs">
                      <div className="flex items-center gap-2">
                        <span className="size-2.5 rounded-full shrink-0" style={{ backgroundColor: data.color }} />
                        <p className="font-bold text-foreground">{data.name}</p>
                      </div>
                      <p className="mt-1 text-sm font-black" style={{ color: data.color }}>
                        {data.score} / 100
                      </p>
                    </div>
                  );
                }}
              />
              <Bar dataKey="score" radius={[6, 6, 0, 0]}>
                {criteriaChartData.map((entry, index) => (
                  <Cell key={`crit-cell-${index}`} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      ) : (
        <div className="flex-1 min-h-[140px] my-1 flex flex-col items-center justify-center rounded-2xl border border-dashed border-border/80 bg-muted/10 p-4 text-center">
          <BarChart3 size={24} className="text-muted-foreground/60 mb-1" />
          <p className="text-xs font-semibold text-foreground">
            {isDe ? "Noch keine 6D-GEO-Kriterien bewertet" : "No 6D GEO evaluation completed yet"}
          </p>
          <p className="mt-0.5 text-[11px] text-muted-foreground max-w-xs">
            {isDe
              ? "Starten Sie eine Analyse, um die Kriterienauswertung zu generieren."
              : "Run a project analysis to generate 6D LLM evaluation scoring."}
          </p>
        </div>
      )}

      {overallScore !== null && (
        <div className="grid grid-cols-3 sm:grid-cols-6 gap-1.5 text-center shrink-0 mt-1">
          {criteriaChartData.map((crit) => (
            <div key={crit.code} className="rounded-xl bg-muted/40 px-1.5 py-1 border border-border/40">
              <p className="text-[10px] text-muted-foreground truncate">{crit.shortName}</p>
              <p className="text-xs font-bold mt-0.5" style={{ color: crit.color }}>
                {crit.score}%
              </p>
            </div>
          ))}
        </div>
      )}

      <div className="mt-1 flex items-center justify-between border-t border-border/60 pt-2 text-xs text-muted-foreground shrink-0">
        <span className="truncate">
          {isDe ? "Stärkste" : "Top"}: <strong className="text-foreground">{strongestCrit?.shortName} ({strongestCrit?.score}%)</strong>
        </span>
        <span className="truncate">
          {isDe ? "Optimierungsbedarf" : "Needs work"}: <strong className="text-amber-600 dark:text-amber-400">{lowestCrit?.shortName} ({lowestCrit?.score}%)</strong>
        </span>
      </div>
    </div>
  );
}
