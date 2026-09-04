"use client";

import React, { useMemo, useState } from "react";
import { Layers, LoaderCircle, Play } from "lucide-react";
import { ProjectContextData } from "../../../types";
import { cn } from "@/lib/utils";

const CATEGORY_COLORS: Record<string, { bg: string; text: string; dot: string }> = {
  studiengangsbeschreibung: { bg: "#3b82f6", text: "text-blue-600 dark:text-blue-400", dot: "bg-blue-500" },
  bewerbung: { bg: "#f97316", text: "text-orange-600 dark:text-orange-400", dot: "bg-orange-500" },
  kontakt_termine: { bg: "#8b5cf6", text: "text-purple-600 dark:text-purple-400", dot: "bg-purple-500" },
  faq: { bg: "#10b981", text: "text-emerald-600 dark:text-emerald-400", dot: "bg-emerald-500" },
  beratung_zielgruppenangebote: { bg: "#ec4899", text: "text-pink-600 dark:text-pink-400", dot: "bg-pink-500" },
  campus_leben: { bg: "#eab308", text: "text-amber-600 dark:text-amber-400", dot: "bg-yellow-500" },
  aktuelles_meldungen_newsletter: { bg: "#06b6d4", text: "text-cyan-600 dark:text-cyan-400", dot: "bg-cyan-500" },
  general: { bg: "#64748b", text: "text-slate-600 dark:text-slate-400", dot: "bg-slate-500" },
};

export function HoneycombClusterWidget({ context }: { context: ProjectContextData }) {
  const { urls, pagesList, loadingPages, locale, onStartAnalysis, starting } = context;
  const isDe = locale === "de";

  const contentTypeDistribution = useMemo(() => {
    if (pagesList.length === 0) return [];

    const counts: Record<string, number> = {};
    pagesList.forEach((p) => {
      const typeName = p.content_type || "General";
      counts[typeName] = (counts[typeName] || 0) + 1;
    });

    const total = pagesList.length;
    const sorted = Object.entries(counts).sort((a, b) => b[1] - a[1]);
    const colorKeys = Object.keys(CATEGORY_COLORS);

    return sorted.map(([name, count], index) => {
      const normalizedKey = name.toLowerCase().replace(/[^a-z0-9]/g, "_");
      const color =
        CATEGORY_COLORS[normalizedKey] ||
        CATEGORY_COLORS[colorKeys[index % colorKeys.length]] ||
        CATEGORY_COLORS.general;
      return {
        name,
        key: normalizedKey,
        count,
        percent: Math.round((count / total) * 100),
        color,
      };
    });
  }, [pagesList]);

  return (
    <div className="flex h-full w-full min-w-0 flex-col justify-between p-4 overflow-hidden">
      <div className="flex items-center justify-between shrink-0">
        <div>
          <h2 className="text-base font-bold tracking-tight text-foreground">
            {isDe ? "URL-Struktur & Inhaltstypen" : "URL Content Honeycomb Cluster"}
          </h2>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {isDe ? "Organische Waben-Verteilung nach Seitentypen" : "Organic honeycomb distribution by page content type"}
          </p>
        </div>
        <span className="text-lg font-bold text-foreground">
          {urls.total} <span className="text-xs font-normal text-muted-foreground">URLs</span>
        </span>
      </div>

      <div className="flex-1 min-h-0 w-full flex flex-col justify-between mt-2">
        {contentTypeDistribution.length > 0 ? (
          <HexagonalCluster categories={contentTypeDistribution} />
        ) : loadingPages ? (
          <div className="flex flex-1 flex-col items-center justify-center rounded-2xl border border-border/40 bg-muted/5 p-4 text-center">
            <LoaderCircle size={22} className="animate-spin text-primary/80 mb-2" />
            <p className="text-xs font-medium text-muted-foreground">
              {isDe ? "Inhaltskategorien werden geladen..." : "Loading content categories..."}
            </p>
          </div>
        ) : (
          <div className="flex flex-1 flex-col items-center justify-center rounded-2xl border border-dashed border-border/80 bg-muted/10 p-4 text-center">
            <Layers size={24} className="text-muted-foreground/60 mb-1" />
            <p className="text-xs font-semibold text-foreground">
              {isDe ? "Noch keine Inhaltskategorien erkannt" : "No content categories identified yet"}
            </p>
            <p className="mt-0.5 text-[11px] text-muted-foreground max-w-xs">
              {isDe
                ? "Starten Sie eine Analyse, um Seiten zu crawlen und nach Kategorien zu clustern."
                : "Start a project analysis to crawl pages and cluster them by category."}
            </p>
            <button
              type="button"
              onClick={() => onStartAnalysis?.()}
              disabled={starting}
              className="mt-2.5 inline-flex items-center gap-1.5 rounded-xl bg-primary px-3 py-1.5 text-xs font-semibold text-primary-foreground hover:opacity-90 shadow-xs transition cursor-pointer"
            >
              {starting ? (
                <LoaderCircle size={12} className="animate-spin" />
              ) : (
                <Play size={12} className="fill-current" />
              )}
              <span>{isDe ? "Analyse starten" : "Start Analysis"}</span>
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

function HexagonalCluster({
  categories,
}: {
  categories: Array<{
    name: string;
    percent: number;
    count: number;
    color: { bg: string; dot: string };
  }>;
}) {
  const [hoveredHex, setHoveredHex] = useState<{
    name: string;
    percent: number;
    count: number;
    color: string;
    x: number;
    y: number;
  } | null>(null);

  const [hoveredCategory, setHoveredCategory] = useState<string | null>(null);

  const hexPoints = useMemo(() => {
    const cx = 300;
    const cy = 100;
    const r = 11.2;
    const dx = Math.sqrt(3) * r;
    const dy = 1.5 * r;

    const rawCoords: Array<{ x: number; y: number; angle: number }> = [];

    for (let row = 0; row <= 10; row++) {
      const y = 16 + row * dy;
      const xOffset = row % 2 === 1 ? 18 + dx / 2 : 18;
      for (let col = 0; col <= 29; col++) {
        const x = xOffset + col * dx;
        const normX = (x - cx) / 285;
        const normY = (y - cy) / 84;
        if (normX * normX + normY * normY <= 1) {
          const angle = Math.atan2(y - cy, x - cx);
          rawCoords.push({ x, y, angle });
        }
      }
    }

    rawCoords.sort((a, b) => a.angle - b.angle);
    const totalHex = rawCoords.length;
    const points: Array<{
      x: number;
      y: number;
      name: string;
      percent: number;
      count: number;
      color: string;
    }> = [];

    let cursor = 0;
    categories.forEach((cat) => {
      const allocated = Math.max(1, Math.round((cat.percent / 100) * totalHex));
      for (let i = 0; i < allocated && cursor < totalHex; i++) {
        points.push({
          x: rawCoords[cursor].x,
          y: rawCoords[cursor].y,
          name: cat.name,
          percent: cat.percent,
          count: cat.count,
          color: cat.color.bg,
        });
        cursor++;
      }
    });

    while (cursor < totalHex) {
      const fallback = categories[0] || { name: "Other", percent: 0, count: 0, color: { bg: "#3b82f6" } };
      points.push({
        x: rawCoords[cursor].x,
        y: rawCoords[cursor].y,
        name: fallback.name,
        percent: fallback.percent,
        count: fallback.count,
        color: fallback.color.bg,
      });
      cursor++;
    }

    return points;
  }, [categories]);

  function getHexagonSvgPoints(cx: number, cy: number, r = 10.8): string {
    const pts: string[] = [];
    for (let i = 0; i < 6; i++) {
      const angle = (Math.PI / 180) * (60 * i - 30);
      const x = cx + r * Math.cos(angle);
      const y = cy + r * Math.sin(angle);
      pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
    }
    return pts.join(" ");
  }

  const activeHoverCategory = hoveredHex?.name ?? hoveredCategory;

  return (
    <div className="relative w-full h-full flex-1 flex flex-col justify-between items-center min-h-0">
      {hoveredHex && (
        <div
          className="pointer-events-none absolute z-30 top-0 rounded-2xl border border-border/80 bg-popover/95 px-4 py-2 shadow-2xl backdrop-blur-md transition-all duration-150 animate-in fade-in zoom-in-95"
          style={{
            left: `${Math.min(85, Math.max(15, (hoveredHex.x / 600) * 100))}%`,
            transform: "translate(-50%, -100%)",
          }}
        >
          <div className="flex items-center gap-2">
            <span
              className="size-2.5 rounded-full shadow-xs shrink-0"
              style={{ backgroundColor: hoveredHex.color }}
            />
            <span className="font-bold text-xs text-foreground whitespace-nowrap">
              {hoveredHex.name}
            </span>
          </div>
          <p className="mt-0.5 text-[11px] font-semibold text-muted-foreground whitespace-nowrap font-mono">
            {hoveredHex.count} URLs · {hoveredHex.percent}% of total
          </p>
        </div>
      )}

      <div className="relative w-full flex-1 min-h-[140px] flex items-center justify-center overflow-hidden">
        <svg
          viewBox="0 0 600 200"
          preserveAspectRatio="xMidYMid meet"
          className="w-full h-full max-h-[360px] select-none drop-shadow-xs overflow-visible"
          onMouseLeave={() => setHoveredHex(null)}
        >
          {hexPoints.map((pt, idx) => {
            const isDimmed = activeHoverCategory !== null && pt.name !== activeHoverCategory;
            const isHovered = hoveredHex?.x === pt.x && hoveredHex?.y === pt.y;

            return (
              <polygon
                key={idx}
                points={getHexagonSvgPoints(pt.x, pt.y, isHovered ? 12.2 : 10.8)}
                fill={pt.color}
                stroke="currentColor"
                strokeWidth={isHovered ? 2.5 : 1.5}
                className={cn(
                  "text-card transition-all duration-200 cursor-pointer origin-center",
                  isHovered && "stroke-foreground text-background scale-115 drop-shadow-md",
                  isDimmed && "opacity-25",
                  !isDimmed && !isHovered && "opacity-95 hover:opacity-100",
                )}
                onMouseEnter={() => setHoveredHex(pt)}
              />
            );
          })}
        </svg>
      </div>

      <div className="mt-2 grid w-full grid-cols-2 sm:grid-cols-4 gap-1.5 border-t border-border/60 pt-2 shrink-0">
        {categories.slice(0, 4).map((cat) => (
          <div
            key={cat.name}
            onMouseEnter={() => setHoveredCategory(cat.name)}
            onMouseLeave={() => setHoveredCategory(null)}
            className={cn(
              "flex items-center justify-between gap-1.5 rounded-xl px-2.5 py-1.5 text-xs transition-all cursor-pointer overflow-hidden",
              activeHoverCategory === cat.name
                ? "bg-muted shadow-xs border border-border"
                : "bg-muted/30 hover:bg-muted/60",
            )}
          >
            <div className="flex items-center gap-1.5 min-w-0">
              <span className={cn("size-2 rounded-full shrink-0", cat.color.dot)} />
              <span className="truncate text-[11px] font-medium text-foreground">{cat.name}</span>
            </div>
            <span className="font-bold text-[11px] text-foreground shrink-0">{cat.percent}%</span>
          </div>
        ))}
      </div>
    </div>
  );
}
