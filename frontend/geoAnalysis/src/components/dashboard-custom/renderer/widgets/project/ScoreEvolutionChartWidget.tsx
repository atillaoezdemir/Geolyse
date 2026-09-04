"use client";

import React, { useMemo } from "react";
import { ArrowDownRight, ArrowUpRight } from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { ProjectContextData } from "../../../types";
import { cn } from "@/lib/utils";

function num(value: number | null | undefined): string {
  if (value === null || value === undefined || Number.isNaN(value)) return "—";
  return Number.isInteger(value) ? String(value) : value.toFixed(1);
}

export function ScoreEvolutionChartWidget({ context }: { context: ProjectContextData }) {
  const { history, analytics, overallScore, scoredPagesCount, coveragePercent, locale } = context;
  const isDe = locale === "de";
  const scoreVal = overallScore !== null ? Math.round(overallScore) : null;

  const evolutionPoints = useMemo(() => {
    const rawPoints = (history?.points ?? []).filter((p) => p.overall_score !== null);
    if (rawPoints.length === 0) {
      if (scoreVal !== null && scoreVal !== undefined) {
        return [{
          id: "current",
          date: isDe ? "Aktuell" : "Current",
          fullDate: isDe ? "Aktuelle Analyse" : "Current Run",
          score: scoreVal,
        }];
      }
      return [];
    }

    return rawPoints.map((p, idx) => {
      const dateObj = new Date(p.analysis_at);
      const dayStr = dateObj.toLocaleDateString(locale, {
        month: "short",
        day: "numeric",
      });
      const timeStr = dateObj.toLocaleTimeString(locale, {
        hour: "2-digit",
        minute: "2-digit",
      });
      return {
        id: p.evaluation_run_id || `pt-${idx}`,
        date: dayStr,
        fullDate: `${dayStr} · ${timeStr}`,
        score: p.overall_score !== null ? Math.round(p.overall_score) : 0,
      };
    });
  }, [history?.points, isDe, locale, scoreVal]);

  const scores = evolutionPoints.map((p) => p.score).filter((s): s is number => typeof s === "number");
  const minScore = scores.length ? Math.min(...scores) : 50;
  const maxScore = scores.length ? Math.max(...scores) : 100;
  const yMin = Math.max(0, Math.floor((minScore - 12) / 10) * 10);
  const yMax = Math.min(100, Math.ceil((maxScore + 8) / 10) * 10);

  return (
    <div className="flex h-full w-full min-w-0 flex-col justify-between p-4 overflow-hidden">
      <div className="flex items-center justify-between shrink-0 mb-1">
        <div>
          <h2 className="text-base font-bold tracking-tight text-foreground">
            {isDe ? "Historischer Score-Verlauf" : "Historical Score Evolution"}
          </h2>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {isDe ? "Entwicklung des GEO-Scores über alle Analyse-Läufe" : "Score progress over analysis runs"}
          </p>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-xl font-black text-foreground">{scoreVal ?? "—"}</span>
          {analytics?.score_delta !== null && analytics?.score_delta !== undefined && (
            <span
              className={cn(
                "inline-flex items-center gap-0.5 rounded-lg px-2 py-0.5 text-xs font-bold",
                analytics.score_delta > 0
                  ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                  : analytics.score_delta < 0
                    ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                    : "bg-muted text-muted-foreground",
              )}
            >
              {analytics.score_delta > 0 ? (
                <ArrowUpRight size={13} />
              ) : analytics.score_delta < 0 ? (
                <ArrowDownRight size={13} />
              ) : null}
              {analytics.score_delta > 0 ? "+" : ""}
              {num(analytics.score_delta)} {isDe ? "vs. vorher" : "vs prev"}
            </span>
          )}
        </div>
      </div>

      {/* Recharts Area Chart */}
      <div className="flex-1 min-h-[140px] w-full my-1">
        {evolutionPoints.length > 0 ? (
          <ResponsiveContainer width="100%" height="100%" minWidth={0}>
            <AreaChart data={evolutionPoints} margin={{ top: 8, right: 10, left: -22, bottom: 0 }}>
              <defs>
                <linearGradient id="scoreProgressGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#ff5500" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#ff5500" stopOpacity={0.0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-border/40" />
              <XAxis
                dataKey="date"
                padding={{ left: 16, right: 16 }}
                tick={{ fill: "currentColor", fontSize: 10 }}
                className="text-muted-foreground"
                axisLine={false}
                tickLine={false}
                height={22}
              />
              <YAxis
                domain={[yMin, yMax]}
                tick={{ fill: "currentColor", fontSize: 10 }}
                className="text-muted-foreground"
                axisLine={false}
                tickLine={false}
                width={30}
              />
              <Tooltip
                content={({ active, payload }) => {
                  if (!active || !payload?.length) return null;
                  const data = payload[0].payload as { date: string; fullDate?: string; score: number };
                  return (
                    <div className="rounded-xl border border-border bg-popover px-3.5 py-2 text-xs font-medium text-popover-foreground shadow-xl">
                      <p className="text-muted-foreground">{data.fullDate || data.date}</p>
                      <p className="text-sm font-bold text-primary mt-0.5">{isDe ? "GEO-Score" : "GEO Score"}: {data.score} / 100</p>
                    </div>
                  );
                }}
              />
              <Area
                type="monotone"
                dataKey="score"
                stroke="#ff5500"
                strokeWidth={2.5}
                fillOpacity={1}
                fill="url(#scoreProgressGradient)"
              />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <div className="flex h-full items-center justify-center text-xs text-muted-foreground">
            {isDe ? "Keine historischen Analysedaten vorhanden." : "No historical analysis data found."}
          </div>
        )}
      </div>

      <div className="mt-1 flex items-center justify-between border-t border-border/60 pt-2 text-xs text-muted-foreground shrink-0">
        <span>{isDe ? "Vorheriger Score" : "Previous score"}: <strong className="text-foreground">{num(analytics?.previous_score)}</strong></span>
        <span>{isDe ? "Abdeckung" : "Scored"}: <strong className="text-foreground">{scoredPagesCount} ({coveragePercent}%)</strong></span>
      </div>
    </div>
  );
}
