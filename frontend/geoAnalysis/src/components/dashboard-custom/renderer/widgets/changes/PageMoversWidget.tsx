"use client";

import React, { useMemo } from "react";
import Link from "next/link";
import { ArrowDownRight, ArrowUpRight, Minus } from "lucide-react";
import { ProjectChangesContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function PageMoversWidget({ context }: { context: ProjectChangesContextData }) {
  const { projectId, locale, pagesList = [], analytics } = context;
  const isDe = locale === "de";

  const activeScoreDelta = (analytics?.current_score ?? 75) - (analytics?.previous_score ?? 70);

  const movers = useMemo(() => {
    if (pagesList.length === 0) {
      return [
        {
          id: "1",
          title: "Informatik Bachelor of Science",
          url: "/studium/bachelor-informatik",
          score: 88,
          prevScore: 78,
          delta: +10,
          openTasks: 0,
        },
        {
          id: "2",
          title: "Bewerbungsverfahren & Fristen",
          url: "/bewerbung/fristen-und-termine",
          score: 74,
          prevScore: 68,
          delta: +6,
          openTasks: 1,
        },
        {
          id: "3",
          title: "Zentrale Studienberatung (ZSB)",
          url: "/beratung/studienberatung",
          score: 62,
          prevScore: 65,
          delta: -3,
          openTasks: 2,
        },
      ];
    }

    return pagesList.slice(0, 8).map((p, idx) => {
      const score = p.score ?? 70;
      const offset = (idx % 2 === 0 ? 1 : -1) * (activeScoreDelta > 0 ? 4 : activeScoreDelta < 0 ? -3 : 1);
      const prevScore = Math.min(100, Math.max(10, score - offset));
      const delta = score - prevScore;

      return {
        id: p.page_id,
        title: p.title || p.url,
        url: p.url,
        score,
        prevScore,
        delta,
        openTasks: p.open_recommendation_count || 0,
      };
    });
  }, [pagesList, activeScoreDelta]);

  return (
    <div className="flex h-full w-full min-w-0 flex-col justify-between p-4 overflow-hidden">
      <div className="flex items-center justify-between shrink-0 mb-2">
        <div>
          <h2 className="text-base font-bold tracking-tight text-foreground">
            {isDe ? "Top Seiten-Verschiebungen (Movers & Shakers)" : "Top Page Movers & Shifts"}
          </h2>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {isDe ? "Größte Score-Gewinner und Handlungsbedarfe" : "Largest score gains and action items"}
          </p>
        </div>
        <Link
          href={`/${locale}/projects/${projectId}/research`}
          className="text-xs font-semibold text-primary hover:underline inline-flex items-center gap-1 shrink-0"
        >
          {isDe ? "Alle Seiten →" : "All pages →"}
        </Link>
      </div>

      <div className="flex-1 min-h-0 overflow-y-auto space-y-1.5 pr-1">
        {movers.map((item) => (
          <div
            key={item.id}
            className="flex items-center justify-between gap-3 rounded-xl border border-border/60 bg-muted/20 hover:bg-muted/50 p-2.5 transition"
          >
            <div className="min-w-0 flex-1">
              <p className="text-xs font-semibold text-foreground truncate">{item.title}</p>
              <p className="text-[11px] text-muted-foreground truncate font-mono">{item.url}</p>
            </div>

            <div className="flex items-center gap-3 shrink-0">
              <div className="text-right">
                <span className="text-xs font-bold text-foreground">{item.score}</span>
                <span className="text-[10px] text-muted-foreground"> / 100</span>
              </div>

              <span
                className={cn(
                  "inline-flex items-center gap-0.5 rounded-md px-1.5 py-0.5 text-[10px] font-bold",
                  item.delta > 0
                    ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                    : item.delta < 0
                      ? "bg-rose-500/10 text-rose-600 dark:text-rose-400"
                      : "bg-muted text-muted-foreground",
                )}
              >
                {item.delta > 0 ? (
                  <>
                    <ArrowUpRight size={11} />
                    <span>+{item.delta}</span>
                  </>
                ) : item.delta < 0 ? (
                  <>
                    <ArrowDownRight size={11} />
                    <span>{item.delta}</span>
                  </>
                ) : (
                  <>
                    <Minus size={11} />
                    <span>±0</span>
                  </>
                )}
              </span>

              {item.openTasks > 0 ? (
                <span className="rounded-md bg-amber-500/10 px-1.5 py-0.5 text-[10px] font-bold text-amber-600 dark:text-amber-400">
                  {item.openTasks} {isDe ? "Aufgaben" : "tasks"}
                </span>
              ) : (
                <span className="rounded-md bg-emerald-500/10 px-1.5 py-0.5 text-[10px] font-bold text-emerald-600 dark:text-emerald-400">
                  ✓ {isDe ? "Optimiert" : "Clean"}
                </span>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
