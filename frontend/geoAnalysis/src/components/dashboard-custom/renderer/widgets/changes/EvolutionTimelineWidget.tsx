"use client";

import React, { useMemo } from "react";
import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  CartesianGrid,
} from "recharts";
import { Calendar, TrendingUp } from "lucide-react";
import { ProjectChangesContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function EvolutionTimelineWidget({ context }: { context: ProjectChangesContextData }) {
  const { locale, analytics, history } = context;
  const isDe = locale === "de";

  const points = useMemo(() => {
    return (history?.points ?? []).filter((p) => p.overall_score !== null);
  }, [history?.points]);

  const currentScore = analytics?.current_score ?? 75;

  const evolutionPoints = useMemo(() => {
    if (points.length === 0) {
      return [{ id: "current", date: "Current", fullDate: "Current Analysis", score: currentScore }];
    }

    const dayCounts = new Map<string, number>();
    points.forEach((p) => {
      const dayStr = new Date(p.analysis_at).toLocaleDateString(locale, {
        month: "short",
        day: "numeric",
      });
      dayCounts.set(dayStr, (dayCounts.get(dayStr) || 0) + 1);
    });

    const hasSameDayRuns = Array.from(dayCounts.values()).some((count) => count > 1);

    return points.map((p, idx) => {
      const dateObj = new Date(p.analysis_at);
      const dayStr = dateObj.toLocaleDateString(locale, {
        month: "short",
        day: "numeric",
      });
      const timeStr = dateObj.toLocaleTimeString(locale, {
        hour: "2-digit",
        minute: "2-digit",
      });
      const fullDate = `${dateObj.toLocaleDateString(locale, { day: "numeric", month: "short", year: "numeric" })} · ${timeStr}`;

      return {
        id: p.evaluation_run_id || `point-${idx}`,
        date: hasSameDayRuns ? `${dayStr}, ${timeStr}` : dayStr,
        fullDate,
        score: p.overall_score,
      };
    });
  }, [points, locale, currentScore]);

  const initialScore = points[0]?.overall_score ?? 60;
  const latestScore = points[points.length - 1]?.overall_score ?? currentScore;
  const totalGain = latestScore - initialScore;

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
            {isDe ? "Historische Score-Entwicklung" : "Historical Score Progression"}
          </h2>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {isDe ? "Kontinuierlicher Trend aller Analysen" : "Continuous timeline trend across all runs"}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span
            className={cn(
              "inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-bold",
              totalGain > 0
                ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                : totalGain < 0
                  ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                  : "bg-muted text-muted-foreground",
            )}
          >
            <TrendingUp size={12} />
            {totalGain > 0 ? `+${totalGain} pts total` : `${totalGain} pts`}
          </span>
        </div>
      </div>

      <div className="flex-1 min-h-[140px] w-full my-1">
        <ResponsiveContainer width="100%" height="100%" minWidth={0}>
          <AreaChart data={evolutionPoints} margin={{ top: 8, right: 10, left: -22, bottom: 0 }}>
            <defs>
              <linearGradient id="chgEvoGrad" x1="0" y1="0" x2="0" y2="1">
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
                const item = payload[0].payload as { fullDate: string; score: number };
                return (
                  <div className="rounded-xl border border-border/80 bg-popover/95 p-2.5 shadow-xl backdrop-blur-md text-xs">
                    <div className="flex items-center gap-1.5 text-muted-foreground font-medium">
                      <Calendar size={12} />
                      <span>{item.fullDate}</span>
                    </div>
                    <p className="mt-1 font-bold text-foreground text-sm">
                      GEO Score: <span className="text-primary">{item.score} / 100</span>
                    </p>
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
              fill="url(#chgEvoGrad)"
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>

      <div className="mt-1 flex items-center justify-between border-t border-border/60 pt-2 text-xs text-muted-foreground shrink-0">
        <span>{points.length} {isDe ? "Analysen dokumentiert" : "analyses tracked"}</span>
        <span className="font-semibold text-foreground">
          {isDe ? "Baseline" : "Baseline"}: {initialScore} → {isDe ? "Aktuell" : "Current"}: {latestScore}
        </span>
      </div>
    </div>
  );
}
