"use client";

import React from "react";
import { Activity, AlertTriangle, FileCheck2, FolderKanban } from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { WorkspaceContextData } from "../../../types";
import { cn } from "@/lib/utils";

export function WorkspaceKpiWidget({ context }: { context: WorkspaceContextData }) {
  const { overview, locale } = context;
  const isDe = locale === "de";
  const totalAttention = overview.open_actions + overview.crawl_pdf_failures;
  const percent = overview.score_coverage !== null ? `${Math.round(overview.score_coverage)}%` : "—";

  return (
    <div
      className={cn(
        "grid gap-3 h-full w-full auto-rows-fr",
        overview.active_analyses
          ? "grid-cols-2 lg:grid-cols-4"
          : "grid-cols-1 sm:grid-cols-3",
      )}
    >
      <MetricCard
        icon={FolderKanban}
        label={isDe ? "Projekte" : "Projects"}
        value={String(overview.project_count)}
        detail={isDe ? `${overview.project_count} aktiv` : `${overview.project_count} active`}
        tone="primary"
      />
      <MetricCard
        icon={FileCheck2}
        label={isDe ? "Score-Abdeckung" : "Score Coverage"}
        value={percent}
        detail={
          isDe
            ? `${overview.scored_pages}/${overview.total_pages} bewertet`
            : `${overview.scored_pages}/${overview.total_pages} evaluated`
        }
        tone="success"
      />
      <MetricCard
        icon={AlertTriangle}
        label={isDe ? "Handlungsbedarf" : "Needs Attention"}
        value={String(totalAttention)}
        detail={
          totalAttention > 0
            ? isDe
              ? `${totalAttention} Aufgaben`
              : `${totalAttention} open actions`
            : isDe
              ? "Alles im grünen Bereich"
              : "All clear"
        }
        tone={totalAttention > 0 ? "warning" : "default"}
      />
      {overview.active_analyses ? (
        <MetricCard
          icon={Activity}
          label={isDe ? "Laufende Analysen" : "Active Runs"}
          value={String(overview.active_analyses)}
          detail={isDe ? `${overview.active_analyses} in Bearbeitung` : `${overview.active_analyses} processing`}
          tone="primary"
        />
      ) : null}
    </div>
  );
}

function MetricCard({
  icon: Icon,
  label,
  value,
  detail,
  tone,
}: {
  icon: LucideIcon;
  label: string;
  value: string;
  detail: string;
  tone: "default" | "primary" | "success" | "warning";
}) {
  const toneClasses = {
    default: "bg-card border-border/80",
    primary: "border-primary/25 bg-primary/[0.035]",
    success: "border-emerald-500/25 bg-emerald-500/[0.025]",
    warning: "border-amber-500/30 bg-amber-500/[0.025]",
  };
  const iconClasses = {
    default: "bg-muted text-muted-foreground",
    primary: "bg-primary/10 text-primary",
    success: "bg-emerald-500/10 text-emerald-600",
    warning: "bg-amber-500/10 text-amber-600",
  };

  return (
    <article className={cn("rounded-2xl border p-4 shadow-xs flex flex-col justify-between overflow-hidden min-w-0 h-full", toneClasses[tone])}>
      <div className="flex items-center justify-between gap-2">
        <span className="truncate text-xs font-semibold text-muted-foreground">{label}</span>
        <span className={cn("flex size-7 shrink-0 items-center justify-center rounded-lg", iconClasses[tone])}>
          <Icon size={14} />
        </span>
      </div>
      <div className="mt-2">
        <p className="text-2xl font-black tracking-tight tabular-nums text-foreground leading-none">{value}</p>
        <p className="mt-1 text-[11px] text-muted-foreground truncate">{detail}</p>
      </div>
    </article>
  );
}
