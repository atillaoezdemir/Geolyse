"use client";

import React, { useState } from "react";
import { Sparkles } from "lucide-react";
import { BenchmarkContextData } from "../../../types";
import type { BenchmarkLeaderboardItem, BenchmarkRadarOverlay } from "@/api/types";
import { cn } from "@/lib/utils";

const PALETTE = [
  { stroke: "#10b981", fill: "rgba(16, 185, 129, 0.18)", name: "emerald", border: "border-emerald-500", text: "text-emerald-600 dark:text-emerald-400", bg: "bg-emerald-500/10" },
  { stroke: "#3b82f6", fill: "rgba(59, 130, 246, 0.18)", name: "blue", border: "border-blue-500", text: "text-blue-600 dark:text-blue-400", bg: "bg-blue-500/10" },
  { stroke: "#f59e0b", fill: "rgba(245, 158, 11, 0.18)", name: "amber", border: "border-amber-500", text: "text-amber-600 dark:text-amber-400", bg: "bg-amber-500/10" },
  { stroke: "#8b5cf6", fill: "rgba(139, 92, 246, 0.18)", name: "purple", border: "border-purple-500", text: "text-purple-600 dark:text-purple-400", bg: "bg-purple-500/10" },
];

export function HeadToHeadRadarWidget({ context }: { context: BenchmarkContextData }) {
  const { analytics, locale } = context;
  const isDe = locale === "de";

  const leaderboard = analytics.leaderboard || [];
  const radarOverlay = analytics.radar_overlay || [];
  const hasRadarData = leaderboard.some((project) =>
    radarOverlay.some((criterion) => hasCriterionScore(project, criterion.criterion_code)),
  );

  return (
    <section className="flex h-full w-full min-h-0 flex-col gap-3 overflow-hidden rounded-3xl border bg-card p-5 shadow-xs">
      <div className="shrink-0">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
            <Sparkles size={16} className="text-primary shrink-0" />
            <span>{isDe ? "6D-GEO-Kriterien Radar-Vergleich" : "6D GEO Criteria Radar Overlay"}</span>
          </h2>
        </div>

        {/* University Color Legend */}
        <div className="flex flex-wrap items-center gap-2 pt-3">
          {leaderboard.map((u, idx) => {
            const color = PALETTE[idx % PALETTE.length];
            const isPrimary = u.role === "primary";
            return (
              <div
                key={u.project_id}
                className={cn(
                  "inline-flex items-center gap-1.5 rounded-lg border px-2 py-0.5 text-[11px] font-medium",
                  color.bg,
                  color.border,
                )}
              >
                <span className="size-2 rounded-full shrink-0" style={{ backgroundColor: color.stroke }} />
                <span className="truncate max-w-[130px] font-semibold text-foreground">
                  {isPrimary ? "⭐ " : ""}{u.name}
                </span>
              </div>
            );
          })}
        </div>
      </div>

      {/* SVG Radar Chart */}
      <div className="flex min-h-[220px] flex-1 items-center justify-center">
        {radarOverlay.length > 0 && hasRadarData ? (
          <InteractiveRadarChart criteria={radarOverlay} projects={leaderboard} />
        ) : (
          <div className="text-center">
            <p className="text-sm font-semibold text-foreground">{isDe ? "Noch keine 6D-Bewertung" : "No 6D evaluation yet"}</p>
            <p className="mt-1 text-xs text-muted-foreground">{isDe ? "Nach der Analyse werden die Kriterien hier verglichen." : "The criteria comparison appears after analysis."}</p>
          </div>
        )}
      </div>

      {/* Criteria Score Breakdown Grid */}
      {hasRadarData && <div className="grid shrink-0 gap-1.5 border-t border-border/60 pt-2 text-xs sm:grid-cols-2">
        {radarOverlay.map((crit) => (
          <div
            key={crit.criterion_code}
            className="rounded-xl border bg-muted/20 px-2.5 py-2 space-y-1"
          >
            <div className="flex items-center justify-between">
              <span className="font-semibold text-foreground truncate text-[11px]">
                {crit.criterion_name}
              </span>
            </div>
            <div className="flex flex-wrap items-center gap-3 pt-0.5">
              {leaderboard.map((u, idx) => {
                const val = u.criteria[crit.criterion_code];
                const hasScore = hasCriterionScore(u, crit.criterion_code);
                const color = PALETTE[idx % PALETTE.length];
                return (
                  <div key={u.project_id} className="inline-flex items-center gap-1 text-[11px]" title={`${u.name}: ${hasScore ? val : "—"}`}>
                    <span className="size-1.5 rounded-full shrink-0" style={{ backgroundColor: color.stroke }} />
                    <span className="font-mono font-bold" style={{ color: color.stroke }}>
                      {hasScore ? val : "—"}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        ))}
      </div>}
    </section>
  );
}

function hasCriterionScore(project: BenchmarkLeaderboardItem, criterionCode: string): boolean {
  return Object.prototype.hasOwnProperty.call(project.criteria, criterionCode)
    && Number.isFinite(project.criteria[criterionCode]);
}

function getCriterionScore(project: BenchmarkLeaderboardItem, criterionCode: string): number {
  const score = project.criteria[criterionCode];
  return typeof score === "number" && Number.isFinite(score) ? score : 0;
}

function InteractiveRadarChart({
  criteria,
  projects,
}: {
  criteria: BenchmarkRadarOverlay[];
  projects: BenchmarkLeaderboardItem[];
}) {
  const [hoveredData, setHoveredData] = useState<{
    x: number;
    y: number;
    projName: string;
    critName: string;
    score: number;
    color: string;
  } | null>(null);

  const size = 300;
  const center = size / 2;
  const radius = 100;
  const numAxes = Math.max(criteria.length, 3);
  const angleStep = (Math.PI * 2) / numAxes;

  const levels = [0.25, 0.5, 0.75, 1.0];

  const getCoordinates = (value: number, axisIndex: number) => {
    const angle = axisIndex * angleStep - Math.PI / 2;
    const r = (value / 100) * radius;
    return {
      x: center + r * Math.cos(angle),
      y: center + r * Math.sin(angle),
    };
  };

  const plottedProjects = projects
    .map((project, index) => ({ project, index }))
    .filter(({ project }) =>
      criteria.every((criterion) => hasCriterionScore(project, criterion.criterion_code)),
    );

  return (
    <div className="relative flex h-full w-full min-h-0 items-center justify-center select-none">
      <svg viewBox={`0 0 ${size} ${size}`} className="h-full w-full overflow-visible" preserveAspectRatio="xMidYMid meet">
        {/* Concentric Web Grid */}
        {levels.map((level, lIdx) => {
          const points = criteria.map((_, i) => {
            const { x, y } = getCoordinates(level * 100, i);
            return `${x},${y}`;
          });
          return (
            <g key={lIdx}>
              <polygon
                points={points.join(" ")}
                fill="none"
                stroke="currentColor"
                className="text-border/60 dark:text-border/40"
                strokeWidth={lIdx === levels.length - 1 ? 1.5 : 1}
                strokeDasharray={lIdx === levels.length - 1 ? undefined : "3 3"}
              />
              <text
                x={center + 4}
                y={center - level * radius + 3}
                className="fill-muted-foreground/60 text-[9px] font-mono select-none"
              >
                {level * 100}
              </text>
            </g>
          );
        })}

        {/* Axes Lines */}
        {criteria.map((_, i) => {
          const { x, y } = getCoordinates(100, i);
          return (
            <line
              key={i}
              x1={center}
              y1={center}
              x2={x}
              y2={y}
              stroke="currentColor"
              className="text-border/80 dark:text-border/50"
              strokeWidth={1}
            />
          );
        })}

        {/* Polygons for each university project */}
        {plottedProjects.map(({ project: proj, index }) => {
          const color = PALETTE[index % PALETTE.length];
          const points = criteria.map((crit, cIdx) => {
            const val = getCriterionScore(proj, crit.criterion_code);
            const { x, y } = getCoordinates(val, cIdx);
            return `${x},${y}`;
          });

          return (
            <g key={proj.project_id} className="cursor-pointer">
              <polygon
                points={points.join(" ")}
                fill={color.fill}
                stroke={color.stroke}
                strokeWidth={2.5}
                className="transition-all duration-300 hover:stroke-[3.5] hover:opacity-95"
              />
              {/* Vertex Dots & Interactive Hover Hit Targets */}
              {criteria.map((crit, cIdx) => {
                const val = getCriterionScore(proj, crit.criterion_code);
                const { x, y } = getCoordinates(val, cIdx);
                const isHovered = hoveredData?.projName === proj.name && hoveredData?.critName === crit.criterion_name;

                return (
                  <g
                    key={cIdx}
                    onMouseEnter={() =>
                      setHoveredData({
                        x,
                        y,
                        projName: proj.name,
                        critName: crit.criterion_name,
                        score: val,
                        color: color.stroke,
                      })
                    }
                    onMouseLeave={() => setHoveredData(null)}
                    className="cursor-pointer"
                  >
                    <circle cx={x} cy={y} r={12} fill="transparent" />
                    <circle
                      cx={x}
                      cy={y}
                      r={isHovered ? 6 : 3.5}
                      fill={color.stroke}
                      stroke="#ffffff"
                      strokeWidth={2}
                      className="transition-all duration-200"
                    />
                  </g>
                );
              })}
            </g>
          );
        })}

        {/* Axis labels */}
        {criteria.map((crit, i) => {
          const { x, y } = getCoordinates(114, i);
          const anchor = x > center + 15 ? "start" : x < center - 15 ? "end" : "middle";
          return (
            <text
              key={i}
              x={x}
              y={y + 4}
              textAnchor={anchor}
              className="fill-foreground font-bold text-[11px] select-none"
            >
              {crit.criterion_name.split(" ")[0]}
            </text>
          );
        })}
      </svg>

      {/* Floating Tooltip */}
      {hoveredData && (
        <div
          className="pointer-events-none absolute z-20 rounded-xl border border-border/80 bg-popover/95 px-3 py-1.5 shadow-xl backdrop-blur-md transition-all text-xs animate-in fade-in-0 zoom-in-95"
          style={{
            left: `${(hoveredData.x / size) * 100}%`,
            top: `${Math.max(6, ((hoveredData.y - 48) / size) * 100)}%`,
            transform: "translateX(-50%)",
          }}
        >
          <div className="flex items-center gap-1.5 font-bold text-foreground">
            <span className="size-2 rounded-full" style={{ backgroundColor: hoveredData.color }} />
            <span>{hoveredData.projName}</span>
          </div>
          <div className="text-[11px] text-muted-foreground">
            {hoveredData.critName}:{" "}
            <strong className="font-mono text-foreground">{hoveredData.score} / 100</strong>
          </div>
        </div>
      )}
    </div>
  );
}
