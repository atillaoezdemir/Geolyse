"use client";

import { useMemo, useState } from "react";
import { createPortal } from "react-dom";
import { ExternalLink, GitCompare, X } from "lucide-react";
import { BenchmarkContextData } from "../../../types";
import type { BenchmarkPageDuel } from "@/api/types";
import { cn } from "@/lib/utils";

export function PageDuelsBattleWidgetV2({ context }: { context: BenchmarkContextData }) {
  const { analytics, locale } = context;
  const isDe = locale === "de";

  const competitorNames = useMemo(
    () => new Map(analytics.leaderboard.map((item) => [item.project_id, item.name])),
    [analytics.leaderboard],
  );

  const groups = useMemo(
    () =>
      Object.entries(
        analytics.page_duels.reduce<Record<string, BenchmarkPageDuel[]>>((all, duel) => {
          const knownName =
            duel.competitor_name && duel.competitor_name !== "undefined"
              ? duel.competitor_name
              : competitorNames.get(duel.competitor_page.project_id);
          const name = knownName || (isDe ? "Mitbewerber" : "Competitor");
          (all[name] ||= []).push(duel);
          return all;
        }, {}),
      ),
    [analytics.page_duels, competitorNames, isDe],
  );

  const [active, setActive] = useState(0);
  const [selected, setSelected] = useState<{ duel: BenchmarkPageDuel; competitorName: string } | null>(null);

  const duels = groups[active]?.[1] || [];
  const activeCompetitor = groups[active]?.[0] || (isDe ? "Mitbewerber" : "Competitor");

  return (
    <section className="flex h-full w-full flex-col rounded-3xl border bg-card p-5 shadow-xs">
      {/* Header with Title and University Filter Pills */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border/60 pb-3">
        <div className="flex flex-wrap items-center gap-2.5">
          <h2 className="mr-1 flex shrink-0 items-center gap-2 text-base font-semibold text-foreground">
            <GitCompare size={17} className="shrink-0 text-primary" />
            <span>{isDe ? "Seitenvergleich" : "Page comparison"}</span>
          </h2>

          {groups.length > 0 && (
            <div className="flex flex-wrap items-center gap-1.5">
              {groups.map(([name, values], index) => (
                <button
                  key={name}
                  type="button"
                  onClick={() => setActive(index)}
                  className={cn(
                    "shrink-0 rounded-full px-3 py-1 text-xs font-semibold transition-all cursor-pointer",
                    active === index
                      ? "bg-primary text-primary-foreground shadow-xs scale-[1.02]"
                      : "bg-muted text-muted-foreground hover:bg-muted/80 hover:text-foreground",
                  )}
                >
                  {name} · {values.length}
                </button>
              ))}
            </div>
          )}
        </div>

        <span className="shrink-0 text-xs font-medium text-muted-foreground">
          {analytics.page_duels.length} {isDe ? "Matches" : "matches"}
        </span>
      </div>

      {/* Duels List */}
      {groups.length ? (
        <div className="mt-3 flex-1 divide-y overflow-y-auto rounded-2xl border">
          {duels.map((duel) => {
            const primaryWins = duel.winner === "primary";
            const difference = Math.abs(duel.primary_page.score - duel.competitor_page.score).toFixed(1);
            return (
              <button
                key={duel.match_id}
                type="button"
                onClick={() => setSelected({ duel, competitorName: activeCompetitor })}
                className="grid w-full grid-cols-[minmax(0,1fr)_auto_minmax(0,1fr)] items-center gap-3 px-4 py-3 text-left hover:bg-muted/50 transition-colors cursor-pointer"
              >
                <span className="truncate text-xs font-semibold">{duel.primary_page.title}</span>
                <span
                  className={cn(
                    "rounded-full px-2 py-1 text-[10px] font-bold border",
                    primaryWins
                      ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border-emerald-500/20"
                      : "bg-amber-500/10 text-amber-700 dark:text-amber-400 border-amber-500/20",
                  )}
                >
                  {primaryWins ? "+" : "−"}
                  {difference}
                </span>
                <span className="truncate text-right text-xs font-semibold">{duel.competitor_page.title}</span>
              </button>
            );
          })}
        </div>
      ) : (
        <p className="mt-8 text-center text-xs text-muted-foreground">
          {isDe ? "Noch keine vergleichbaren Seiten bewertet." : "No comparable evaluated pages yet."}
        </p>
      )}

      {selected ? (
        <DuelModal
          duel={selected.duel}
          competitorName={selected.competitorName}
          isDe={isDe}
          onClose={() => setSelected(null)}
        />
      ) : null}
    </section>
  );
}

function DuelModal({
  duel,
  competitorName,
  isDe,
  onClose,
}: {
  duel: BenchmarkPageDuel;
  competitorName: string;
  isDe: boolean;
  onClose: () => void;
}) {
  if (typeof document === "undefined") return null;
  const difference = Math.abs(duel.primary_page.score - duel.competitor_page.score).toFixed(1);
  return createPortal(
    <div
      className="fixed inset-0 z-[100] flex items-center justify-center bg-black/55 p-4 backdrop-blur-sm"
      onMouseDown={onClose}
    >
      <section
        role="dialog"
        aria-modal="true"
        aria-label={isDe ? "Seitenvergleich" : "Page comparison"}
        onMouseDown={(event) => event.stopPropagation()}
        className="w-full max-w-4xl rounded-3xl border bg-card p-6 shadow-2xl"
      >
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-sm font-semibold text-primary">
              {duel.match_type === "auto_content_type"
                ? isDe
                  ? "Automatische Zuordnung"
                  : "Automatic match"
                : isDe
                  ? "Manuelle Zuordnung"
                  : "Manual match"}
            </p>
            <h3 className="mt-1 text-xl font-semibold">{isDe ? "Seitenvergleich" : "Page comparison"}</h3>
            <p className="mt-1 text-sm text-muted-foreground">
              {isDe ? `Score-Differenz: ${difference}` : `Score difference: ${difference}`}
            </p>
          </div>
          <button onClick={onClose} className="rounded-xl border p-2 hover:bg-muted cursor-pointer transition-colors">
            <X size={18} />
          </button>
        </div>
        <div className="mt-6 grid gap-4 sm:grid-cols-2">
          <DuelPage page={duel.primary_page} label={isDe ? "Ihre Hochschule" : "Your institution"} />
          <DuelPage page={duel.competitor_page} label={competitorName} />
        </div>
        <div className="mt-5 rounded-2xl bg-muted/60 p-4 text-sm text-muted-foreground">
          <b className="text-foreground">{isDe ? "Zuordnungshinweis: " : "Match note: "}</b>
          {duel.notes ||
            (isDe
              ? "Diese Seiten wurden als vergleichbare Inhalte zugeordnet."
              : "These pages were paired as comparable content.")}
        </div>
      </section>
    </div>,
    document.body,
  );
}

function DuelPage({
  page,
  label,
}: {
  page: BenchmarkPageDuel["primary_page"] | BenchmarkPageDuel["competitor_page"];
  label: string;
}) {
  return (
    <article className="rounded-2xl border p-4">
      <div className="flex items-center justify-between gap-2">
        <p className="truncate text-xs font-bold">{label}</p>
        <b>
          {page.score} <span className="text-xs text-muted-foreground">/100</span>
        </b>
      </div>
      <p className="mt-3 text-sm font-semibold">{page.title}</p>
      <a
        href={page.url}
        target="_blank"
        rel="noreferrer"
        className="mt-2 inline-flex max-w-full items-center gap-1 truncate text-xs text-primary hover:underline"
      >
        <span className="truncate">{page.url}</span>
        <ExternalLink size={12} />
      </a>
    </article>
  );
}
