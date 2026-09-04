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
import { getHistoricalComparison } from "./comparison";

export function TierMigrationWidget({ context }: { context: ProjectChangesContextData }) {
  const { locale, analytics, history, benchmarkMode = "previous" } = context;
  const isDe = locale === "de";
  const comparison = getHistoricalComparison(history, benchmarkMode);

  const tierMigrationData = (() => {
    const currentBands = new Map(
      (comparison.current?.score_bands ?? analytics?.score_bands ?? []).map((band) => [band.label, band.count]),
    );
    const targetBands = new Map((comparison.target?.score_bands ?? []).map((band) => [band.label, band.count]));
    const bandCount = (bands: Map<string, number>, labels: string[]) =>
      labels.reduce((sum, label) => sum + (bands.get(label) ?? 0), 0);

    return [
      {
        tier: "0–39",
        name: isDe ? "Kritisch (0-39)" : "Critical (0-39)",
        current: bandCount(currentBands, ["0–19", "20–39"]),
        target: bandCount(targetBands, ["0–19", "20–39"]),
      },
      {
        tier: "40–59",
        name: isDe ? "Ausbaufähig (40-59)" : "Fair (40-59)",
        current: bandCount(currentBands, ["40–59"]),
        target: bandCount(targetBands, ["40–59"]),
      },
      {
        tier: "60–79",
        name: isDe ? "Gut (60-79)" : "Good (60-79)",
        current: bandCount(currentBands, ["60–79"]),
        target: bandCount(targetBands, ["60–79"]),
      },
      {
        tier: "80–100",
        name: isDe ? "Exzellent (80-100)" : "Excellent (80-100)",
        current: bandCount(currentBands, ["80–100"]),
        target: bandCount(targetBands, ["80–100"]),
      },
    ];
  })();

  return (
    <div className="flex h-full w-full min-w-0 flex-col justify-between p-4 overflow-hidden">
      <div className="flex items-center justify-between shrink-0 mb-1">
        <div>
          <h2 className="text-base font-bold tracking-tight text-foreground">
            {isDe ? "Score-Bänder Verschiebung" : "Score Tier Distribution Shift"}
          </h2>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {isDe ? "Seitenwanderung zwischen Qualitätsklassen" : "Pages migration across quality brackets"}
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
            data={tierMigrationData}
            margin={{ top: 8, right: 10, left: -22, bottom: 0 }}
            barGap={4}
          >
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="currentColor" className="text-border/40" />
            <XAxis
              dataKey="tier"
              tick={{ fill: "currentColor", fontSize: 10 }}
              className="text-muted-foreground font-medium"
              axisLine={false}
              tickLine={false}
              height={22}
              interval={0}
            />
            <YAxis
              tick={{ fill: "currentColor", fontSize: 10 }}
              className="text-muted-foreground"
              axisLine={false}
              tickLine={false}
              width={30}
            />
            <Tooltip
              content={({ active, payload }) => {
                if (!active || !payload?.length) return null;
                const d = payload[0].payload as { name: string; current: number; target: number };
                return (
                  <div className="rounded-xl border border-border/80 bg-popover/95 p-2.5 shadow-xl backdrop-blur-md text-xs">
                    <p className="font-bold text-foreground">{d.name}</p>
                    <div className="mt-1 flex items-center gap-3">
                      <span className="text-[#ff5500] font-semibold">Current: {d.current} URLs</span>
                      <span className="text-[#818cf8] font-semibold">Target: {d.target} URLs</span>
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

      <div className="mt-1 grid grid-cols-4 gap-1.5 border-t border-border/60 pt-2 shrink-0">
        {tierMigrationData.map((item) => {
          const delta = item.current - item.target;
          return (
            <div key={item.tier} className="flex flex-col rounded-xl bg-muted/30 p-1.5 text-center">
              <span className="text-[10px] text-muted-foreground">{item.tier}</span>
              <div className="flex items-center justify-center gap-1 font-bold text-xs">
                <span>{item.current}</span>
                <span
                  className={cn(
                    "text-[10px]",
                    delta > 0 ? "text-emerald-500" : delta < 0 ? "text-rose-500" : "text-muted-foreground",
                  )}
                >
                  {delta > 0 ? `+${delta}` : delta === 0 ? "±0" : delta}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
