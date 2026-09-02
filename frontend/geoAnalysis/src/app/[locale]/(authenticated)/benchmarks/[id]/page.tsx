"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  Award,
  BarChart3,
  CheckCircle2,
  Download,
  ExternalLink,
  GitCompare,
  Lightbulb,
  LoaderCircle,
  Play,
  RotateCw,
  Sparkles,
  Trophy,
} from "lucide-react";
import Link from "next/link";

import {
  getBenchmarkAnalytics,
  triggerClusterAnalysis,
} from "@/api/benchmarks";
import { triggerProjectAnalysis } from "@/api/pipelines";
import { activeRunFromError } from "@/lib/pipeline-runs";
import type {
  BenchmarkLeaderboardItem,
  BenchmarkRadarOverlay,
} from "@/api/types";
import { ResourceState } from "@/components/project/resource-state";
import { useResource } from "@/hooks/use-resource";
import { cn } from "@/lib/utils";

const PALETTE = [
  { stroke: "#10b981", fill: "rgba(16, 185, 129, 0.18)", name: "emerald", border: "border-emerald-500", text: "text-emerald-600 dark:text-emerald-400", bg: "bg-emerald-500/10" },
  { stroke: "#3b82f6", fill: "rgba(59, 130, 246, 0.18)", name: "blue", border: "border-blue-500", text: "text-blue-600 dark:text-blue-400", bg: "bg-blue-500/10" },
  { stroke: "#f59e0b", fill: "rgba(245, 158, 11, 0.18)", name: "amber", border: "border-amber-500", text: "text-amber-600 dark:text-amber-400", bg: "bg-amber-500/10" },
  { stroke: "#8b5cf6", fill: "rgba(139, 92, 246, 0.18)", name: "purple", border: "border-purple-500", text: "text-purple-600 dark:text-purple-400", bg: "bg-purple-500/10" },
];

export default function BenchmarkClusterDetailPage() {
  const { id, locale } = useParams<{ id: string; locale: string }>();
  const router = useRouter();
  const isDe = locale === "de";

  const fetchAnalytics = useCallback(() => getBenchmarkAnalytics(id), [id]);
  const resource = useResource(fetchAnalytics, Boolean(id));

  const [isTriggeringAll, setIsTriggeringAll] = useState(false);
  const [startingProjectId, setStartingProjectId] = useState<string | null>(null);
  const [triggerNotice, setTriggerNotice] = useState<string | null>(null);

  // Auto-poll if any project is currently running or queued
  const hasRunningProjects = useMemo(() => {
    return resource.data?.leaderboard?.some(
      (item) => item.status === "running" || item.status === "queued",
    );
  }, [resource.data?.leaderboard]);

  useEffect(() => {
    if (!hasRunningProjects) return;
    const interval = setInterval(() => {
      void resource.reload();
    }, 4000);
    return () => clearInterval(interval);
  }, [hasRunningProjects, resource]);

  const handleTriggerAll = async () => {
    setIsTriggeringAll(true);
    setTriggerNotice(null);
    try {
      const results = await triggerClusterAnalysis(id);
      const successful = results.filter((r) => r.status === "triggered");
      const failed = results.filter((r) => r.status === "failed");

      if (failed.length === 0) {
        setTriggerNotice(
          isDe
            ? `🚀 Analysen für alle ${successful.length} Hochschulen erfolgreich gestartet! Der Fortschritt wird automatisch aktualisiert.`
            : `🚀 Analysis pipelines started for all ${successful.length} universities! Live progress is tracking automatically.`,
        );
      } else {
        setTriggerNotice(
          isDe
            ? `⚠️ ${successful.length} Analysen gestartet, ${failed.length} fehlgeschlagen.`
            : `⚠️ ${successful.length} analyses started, ${failed.length} failed.`,
        );
      }
      await resource.reload();
    } catch {
      setTriggerNotice(
        isDe ? "Fehler beim Starten der Cluster-Analysen." : "Failed to queue cluster analysis.",
      );
    } finally {
      setIsTriggeringAll(false);
    }
  };

  const handleTriggerSingle = async (projectId: string) => {
    setStartingProjectId(projectId);
    try {
      await triggerProjectAnalysis(projectId);
      await resource.reload();
    } catch (err) {
      const activeRun = activeRunFromError(err);
      if (activeRun) {
        router.push(`/${locale}/projects/${projectId}/analysis/${activeRun.id}`);
      } else {
        console.error("Failed to start project analysis", err);
      }
    } finally {
      setStartingProjectId(null);
    }
  };

  const exportCSV = () => {
    if (!resource.data) return;
    const analytics = resource.data;
    const rows = [
      ["Benchmark Report", analytics.name],
      ["Generated Date", new Date().toISOString()],
      [],
      ["Leaderboard - University", "Domain", "Role", "Overall Score", "Star Rating", "Total Pages", "Status"],
    ];

    analytics.leaderboard.forEach((item) => {
      rows.push([
        `"${item.name.replace(/"/g, '""')}"`,
        `"${item.domain}"`,
        `"${item.role}"`,
        `"${item.overall_score}"`,
        `"${item.star_rating}"`,
        `"${item.total_pages}"`,
        `"${item.status}"`,
      ]);
    });

    rows.push([]);
    rows.push(["6D Criteria Comparison", ...analytics.leaderboard.map((l) => `"${l.domain}"`)]);
    analytics.radar_overlay.forEach((crit) => {
      rows.push([
        `"${crit.criterion_name}"`,
        ...analytics.leaderboard.map((l) => `"${crit.scores[l.project_id] || 0}"`),
      ]);
    });

    const csvContent = "data:text/csv;charset=utf-8," + rows.map((e) => e.join(",")).join("\n");
    const encodedUri = encodeURI(csvContent);
    const link = document.createElement("a");
    link.setAttribute("href", encodedUri);
    link.setAttribute("download", `geolyse-benchmark-${analytics.name.toLowerCase().replace(/\s+/g, "-")}.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  if (resource.isLoading || resource.error || !resource.data) {
    return <ResourceState loading={resource.isLoading} error={resource.error} onRetry={resource.reload} />;
  }

  const analytics = resource.data;
  const leaderboard = analytics.leaderboard || [];
  const primaryUni = leaderboard.find((item) => item.role === "primary") || leaderboard[0];

  return (
    <div className="w-full max-w-full space-y-8 pb-16">
      {/* Header Banner */}
      <header className="rounded-3xl border bg-card p-6 shadow-sm md:p-8 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <Link
            href={`/${locale}/benchmarks`}
            className="inline-flex items-center gap-2 text-xs font-semibold text-muted-foreground hover:text-foreground transition"
          >
            <ArrowLeft size={15} />
            <span>{isDe ? "Zurück zur Benchmark-Übersicht" : "Back to benchmarks"}</span>
          </Link>

          {analytics.preset_key && (
            <span className="rounded-full bg-primary/10 border border-primary/20 px-3 py-1 text-xs font-semibold text-primary flex items-center gap-1.5">
              <Award size={13} />
              <span>Preset: {analytics.preset_key}</span>
            </span>
          )}
        </div>

        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-5 border-b pb-6">
          <div className="space-y-1">
            <h1 className="text-3xl font-bold tracking-tight text-foreground">{analytics.name}</h1>
            {analytics.description && (
              <p className="max-w-3xl text-xs sm:text-sm text-muted-foreground leading-relaxed">
                {analytics.description}
              </p>
            )}
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={exportCSV}
              className="inline-flex items-center gap-2 rounded-xl border bg-background px-4 py-2.5 text-xs font-semibold text-foreground hover:bg-muted shadow-sm transition cursor-pointer"
            >
              <Download size={14} className="text-muted-foreground" />
              <span>{isDe ? "CSV-Bericht exportieren" : "Export CSV"}</span>
            </button>

            <button
              type="button"
              disabled={isTriggeringAll}
              onClick={() => void handleTriggerAll()}
              className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2.5 text-xs font-semibold text-primary-foreground hover:opacity-90 shadow-sm transition disabled:opacity-50 cursor-pointer"
            >
              {isTriggeringAll ? (
                <LoaderCircle size={14} className="animate-spin" />
              ) : (
                <Play size={14} className="fill-current" />
              )}
              <span>{isDe ? "Alle Hochschulen analysieren" : "Run Full Cluster Analysis"}</span>
            </button>
          </div>
        </div>

        {triggerNotice && (
          <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/10 p-4 text-xs font-semibold text-emerald-800 dark:text-emerald-200 flex items-center gap-2 animate-in fade-in-0">
            <CheckCircle2 size={16} className="shrink-0 text-emerald-600" />
            <span>{triggerNotice}</span>
          </div>
        )}

        {/* Quick Member Legend Bar */}
        <div className="flex flex-wrap items-center gap-3 pt-1">
          <span className="text-xs font-semibold text-muted-foreground">{isDe ? "Legende:" : "Legend:"}</span>
          {leaderboard.map((item, idx) => {
            const color = PALETTE[idx % PALETTE.length];
            return (
              <div
                key={item.project_id}
                className={cn(
                  "inline-flex items-center gap-2 rounded-xl border px-3 py-1.5 text-xs font-semibold",
                  color.border,
                  color.bg,
                )}
              >
                <span className="size-2.5 rounded-full" style={{ backgroundColor: color.stroke }} />
                <span className="text-foreground">{item.name}</span>
                {item.role === "primary" && (
                  <span className="text-[10px] uppercase font-bold text-primary">({isDe ? "Haupt" : "Primary"})</span>
                )}
              </div>
            );
          })}
        </div>
      </header>

      {/* 1. Executive Multi-University Leaderboard */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
            <Trophy size={18} className="text-amber-500" />
            <span>{isDe ? "Hochschul-Leaderboard & Gesamt-GEO-Score" : "Executive GEO Leaderboard"}</span>
          </h2>
          <span className="text-xs text-muted-foreground">
            {isDe ? "Sortiert nach Gesamtpunktzahl (0–100)" : "Ranked by overall score (0–100)"}
          </span>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {leaderboard.map((item, idx) => {
            const color = PALETTE[idx % PALETTE.length];
            const rankLabel = idx === 0 ? "🥇 1st Place" : idx === 1 ? "🥈 2nd Place" : "🥉 3rd Place";
            const isRunning = item.status === "running" || item.status === "queued";
            const isUnanalyzed = item.status === "not_analyzed" || (item.overall_score === 0 && item.total_pages === 0);
            const isFailed = item.status === "failed";

            return (
              <article
                key={item.project_id}
                className={cn(
                  "relative rounded-3xl border bg-card p-6 shadow-sm space-y-4 overflow-hidden transition hover:shadow-md flex flex-col justify-between",
                  idx === 0 && item.overall_score > 0 && "border-amber-500/40 ring-1 ring-amber-500/20",
                  item.role === "primary" && "bg-gradient-to-b from-primary/[0.03] to-card",
                )}
              >
                <div className="space-y-4">
                  {/* Header Row */}
                  <div className="flex items-start justify-between gap-3">
                    <div className="space-y-1 min-w-0">
                      <span className="rounded-md bg-muted px-2 py-0.5 text-[10px] font-bold text-muted-foreground uppercase">
                        {item.overall_score > 0 ? rankLabel : isDe ? "Bereit für Analyse" : "Ready for Analysis"}
                      </span>
                      <h3 className="text-base font-bold text-foreground truncate">{item.name}</h3>
                      <a
                        href={item.website_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-xs text-muted-foreground hover:text-foreground font-mono flex items-center gap-1 truncate"
                      >
                        <span>{item.domain}</span>
                        <ExternalLink size={11} className="shrink-0" />
                      </a>
                    </div>

                    {item.role === "primary" ? (
                      <span className="rounded-lg bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border border-emerald-500/30 px-2 py-1 text-[11px] font-bold shrink-0">
                        ⭐ {isDe ? "Ihre Hochschule" : "Primary"}
                      </span>
                    ) : (
                      <span className="rounded-lg bg-muted text-muted-foreground border px-2 py-1 text-[11px] font-medium shrink-0">
                        {isDe ? "Mitbewerber" : "Competitor"}
                      </span>
                    )}
                  </div>

                  {/* Score Big Display */}
                  <div className="flex items-baseline justify-between border-y py-3">
                    <div>
                      <span className="text-3xl font-extrabold tracking-tight text-foreground">
                        {item.overall_score}
                      </span>
                      <span className="text-sm font-semibold text-muted-foreground"> / 100</span>
                    </div>

                    <div className="text-right">
                      <div className="text-xs font-bold text-amber-500">
                        ★ {item.star_rating.toFixed(1)} / 5.0
                      </div>
                      <span className="text-[11px] text-muted-foreground font-medium">
                        {item.total_pages} {isDe ? "Seiten" : "Pages"}
                      </span>
                    </div>
                  </div>

                  {/* Progress Bar */}
                  <div className="space-y-1.5">
                    <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
                      <div
                        className="h-full rounded-full transition-all duration-500"
                        style={{
                          width: `${item.overall_score}%`,
                          backgroundColor: color.stroke,
                        }}
                      />
                    </div>
                  </div>

                  {/* Status / Trigger Box */}
                  {isRunning ? (
                    <div className="flex items-center justify-between rounded-xl bg-blue-500/10 border border-blue-500/30 p-2.5 text-xs">
                      <div className="flex items-center gap-2 text-blue-700 dark:text-blue-300 font-semibold">
                        <LoaderCircle size={14} className="animate-spin text-blue-600" />
                        <span>{isDe ? "Wird analysiert…" : "Analyzing…"}</span>
                      </div>
                      {item.latest_pipeline_run_id && (
                        <Link
                          href={`/${locale}/projects/${item.project_id}/analysis/${item.latest_pipeline_run_id}`}
                          className="inline-flex items-center gap-1 font-semibold text-primary hover:underline text-[11px]"
                        >
                          <span>{isDe ? "Live-Status" : "Live View"}</span>
                          <ExternalLink size={11} />
                        </Link>
                      )}
                    </div>
                  ) : isFailed ? (
                    <div className="flex items-center justify-between rounded-xl bg-destructive/10 border border-destructive/30 p-2.5 text-xs">
                      <div className="space-y-0.5 min-w-0 pr-2">
                        <span className="text-[11px] font-semibold text-destructive flex items-center gap-1">
                          <AlertCircle size={13} />
                          <span>{isDe ? "Fehlgeschlagen" : "Failed"}</span>
                        </span>
                      </div>
                      <button
                        type="button"
                        disabled={startingProjectId === item.project_id}
                        onClick={() => void handleTriggerSingle(item.project_id)}
                        className="inline-flex items-center gap-1 rounded-lg bg-destructive text-destructive-foreground px-2.5 py-1 text-xs font-semibold hover:opacity-90 disabled:opacity-50 cursor-pointer shadow-xs shrink-0"
                      >
                        <RotateCw size={11} />
                        <span>{isDe ? "Wiederholen" : "Retry"}</span>
                      </button>
                    </div>
                  ) : isUnanalyzed ? (
                    <div className="flex items-center justify-between rounded-xl bg-muted/40 border border-border p-2.5 text-xs">
                      <span className="text-[11px] font-medium text-muted-foreground flex items-center gap-1">
                        <AlertCircle size={12} className="text-amber-500 shrink-0" />
                        <span>{isDe ? "Noch nicht analysiert" : "Not analyzed"}</span>
                      </span>
                      <button
                        type="button"
                        disabled={startingProjectId === item.project_id}
                        onClick={() => void handleTriggerSingle(item.project_id)}
                        className="inline-flex items-center gap-1.5 rounded-lg bg-primary px-3 py-1 text-xs font-semibold text-primary-foreground hover:opacity-90 disabled:opacity-50 cursor-pointer shadow-xs"
                      >
                        {startingProjectId === item.project_id ? (
                          <LoaderCircle size={12} className="animate-spin" />
                        ) : (
                          <Play size={11} className="fill-current" />
                        )}
                        <span>{isDe ? "Analyse starten" : "Start Analysis"}</span>
                      </button>
                    </div>
                  ) : null}
                </div>

                {/* Project Hub Direct Link */}
                <div className="pt-3 border-t mt-3 flex items-center justify-end">
                  <Link
                    href={`/${locale}/projects/${item.project_id}/overview`}
                    className="inline-flex items-center gap-1 text-xs font-semibold text-primary hover:underline"
                  >
                    <span>{isDe ? "Zum Einzel-Dashboard" : "Open Single Project"}</span>
                    <ArrowRight size={13} />
                  </Link>
                </div>
              </article>
            );
          })}
        </div>
      </section>

      {/* 2. 6D Comparative Radar Chart Overlay & Category Comparison */}
      <div className="grid gap-6 lg:grid-cols-12">
        {/* Radar Overlay */}
        <section className="rounded-3xl border bg-card p-6 shadow-sm lg:col-span-6 space-y-4">
          <div>
            <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
              <Sparkles size={16} className="text-primary" />
              <span>{isDe ? "6D-GEO-Kriterien Radar-Vergleich" : "6D GEO Criteria Radar Overlay"}</span>
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Direkter Vergleich der 6 generativen Optimierungsdimensionen."
                : "Multidimensional comparison across all 6 GEO evaluation criteria."}
            </p>
          </div>

          <div className="py-2 flex items-center justify-center">
            <ComparativeRadarChart
              criteria={analytics.radar_overlay}
              projects={leaderboard}
            />
          </div>

          {/* Criteria Score Table */}
          <div className="divide-y text-xs">
            {analytics.radar_overlay.map((crit) => (
              <div key={crit.criterion_code} className="flex items-center justify-between py-2">
                <span className="font-medium text-foreground">{crit.criterion_name}</span>
                <div className="flex items-center gap-3">
                  {leaderboard.map((u, idx) => {
                    const val = crit.scores[u.project_id] ?? 0;
                    const color = PALETTE[idx % PALETTE.length];
                    return (
                      <span key={u.project_id} className="font-bold font-mono" style={{ color: color.stroke }}>
                        {val}
                      </span>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
        </section>

        {/* Category Progression Bars */}
        <section className="rounded-3xl border bg-card p-6 shadow-sm lg:col-span-6 space-y-4">
          <div>
            <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
              <BarChart3 size={16} className="text-primary" />
              <span>{isDe ? "Inhaltskategorien im Vergleich" : "Content Category Benchmarks"}</span>
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Welche Hochschule performt in welchen Seitentypen am besten?"
                : "Category-by-category score comparison across canonical page types."}
            </p>
          </div>

          <div className="space-y-4 pt-2">
            {analytics.category_benchmarks.map((cat) => (
              <div key={cat.category_code} className="rounded-2xl border bg-muted/20 p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-foreground">{cat.category_name}</span>
                  <span className="text-[10px] font-mono text-muted-foreground">{cat.category_code}</span>
                </div>

                <div className="space-y-2">
                  {leaderboard.map((u, idx) => {
                    const color = PALETTE[idx % PALETTE.length];
                    const catScore = cat.project_scores[u.project_id]?.score ?? 0;

                    return (
                      <div key={u.project_id} className="space-y-1">
                        <div className="flex items-center justify-between text-[11px]">
                          <span className="font-medium text-muted-foreground">{u.name}</span>
                          <span className="font-bold text-foreground">{catScore} / 100</span>
                        </div>
                        <div className="h-2 w-full overflow-hidden rounded-full bg-muted">
                          <div
                            className="h-full rounded-full transition-all duration-300"
                            style={{
                              width: `${catScore}%`,
                              backgroundColor: color.stroke,
                            }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            ))}
          </div>
        </section>
      </div>

      {/* 3. 1-to-1 Core Page Duels (Head-to-Head Split Cards) */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="space-y-0.5">
            <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
              <GitCompare size={18} className="text-primary" />
              <span>{isDe ? "Birebir Eşdeğer Sayfa Düelloları (1-to-1 Core Page Duels)" : "1-to-1 Core Page Duels"}</span>
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Hauptprojekt ve Mitbewerberlerin eşleşen amiral gemisi sayfaları kafa kafaya kıyaslanır."
                : "Head-to-head comparison of matched flagship program and admissions pages."}
            </p>
          </div>
        </div>

        {analytics.page_duels && analytics.page_duels.length ? (
          <div className="grid gap-4">
            {analytics.page_duels.map((duel, index) => {
              const primaryWon = duel.winner === "primary";

              return (
                <article
                  key={duel.match_id || index}
                  className="rounded-3xl border bg-card p-6 shadow-sm space-y-4 hover:border-primary/30 transition"
                >
                  <div className="flex items-center justify-between border-b pb-3">
                    <span className="rounded-md bg-muted px-2.5 py-1 text-xs font-semibold text-muted-foreground">
                      Match #{index + 1} · {duel.match_type}
                    </span>
                    <span
                      className={cn(
                        "rounded-full px-3 py-0.5 text-xs font-bold",
                        primaryWon
                          ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 border border-emerald-500/30"
                          : "bg-blue-500/10 text-blue-700 dark:text-blue-300 border border-blue-500/30",
                      )}
                    >
                      {primaryWon
                        ? isDe
                          ? "🏆 Ihre Hochschule führt"
                          : "🏆 Primary Institution Leads"
                        : isDe
                          ? "Mitbewerber führt"
                          : "Competitor Leads"}
                    </span>
                  </div>

                  {/* 2-Column Split View */}
                  <div className="grid gap-4 md:grid-cols-2">
                    {/* Primary Side */}
                    <div className="rounded-2xl border border-emerald-500/30 bg-emerald-500/5 p-4 space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="text-[11px] font-bold text-emerald-700 dark:text-emerald-300 uppercase">
                          ⭐ {primaryUni ? primaryUni.name : "Primary"}
                        </span>
                        <span className="text-lg font-bold text-foreground">
                          {duel.primary_page.score} <span className="text-xs text-muted-foreground">/ 100</span>
                        </span>
                      </div>
                      <h4 className="text-sm font-semibold text-foreground break-words">
                        {duel.primary_page.title}
                      </h4>
                      <a
                        href={duel.primary_page.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-xs text-muted-foreground hover:text-foreground truncate flex items-center gap-1 font-mono"
                      >
                        <span className="truncate">{duel.primary_page.url}</span>
                        <ExternalLink size={11} className="shrink-0" />
                      </a>
                    </div>

                    {/* Competitor Side */}
                    <div className="rounded-2xl border border-border bg-muted/20 p-4 space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="text-[11px] font-bold text-muted-foreground uppercase">
                          {isDe ? "Mitbewerber-Seite" : "Competitor Page"}
                        </span>
                        <span className="text-lg font-bold text-foreground">
                          {duel.competitor_page.score} <span className="text-xs text-muted-foreground">/ 100</span>
                        </span>
                      </div>
                      <h4 className="text-sm font-semibold text-foreground break-words">
                        {duel.competitor_page.title}
                      </h4>
                      <a
                        href={duel.competitor_page.url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-xs text-muted-foreground hover:text-foreground truncate flex items-center gap-1 font-mono"
                      >
                        <span className="truncate">{duel.competitor_page.url}</span>
                        <ExternalLink size={11} className="shrink-0" />
                      </a>
                    </div>
                  </div>

                  {/* AI Difference & Gap Insight */}
                  {duel.notes && (
                    <div className="flex items-start gap-2.5 rounded-2xl bg-muted/50 p-3.5 text-xs text-muted-foreground">
                      <Lightbulb size={16} className="text-amber-500 shrink-0 mt-0.5" />
                      <div className="space-y-1">
                        <strong className="text-foreground font-semibold">
                          {isDe ? "GEO-Fakten & Kıyaslama Notu:" : "GEO Gap & Competitive Insight:"}
                        </strong>
                        <p className="leading-relaxed">{duel.notes}</p>
                      </div>
                    </div>
                  )}
                </article>
              );
            })}
          </div>
        ) : (
          <div className="rounded-3xl border bg-card p-10 text-center space-y-2">
            <GitCompare size={24} className="mx-auto text-muted-foreground" />
            <h4 className="text-sm font-semibold text-foreground">
              {isDe ? "Noch keine 1-e-1 Seitenpaare vorhanden" : "No 1-to-1 page pairs matched yet"}
            </h4>
            <p className="text-xs text-muted-foreground max-w-sm mx-auto">
              {isDe
                ? "Sobald die Hochschulen analysiert wurden, werden die passenden Studiengangsseiten automatisch gepaart."
                : "Flagship pages will be automatically paired and evaluated once full project analysis finishes."}
            </p>
          </div>
        )}
      </section>
    </div>
  );
}

// Multi-Polygon SVG Radar Chart Component
function ComparativeRadarChart({
  criteria,
  projects,
}: {
  criteria: BenchmarkRadarOverlay[];
  projects: BenchmarkLeaderboardItem[];
}) {
  const size = 320;
  const center = size / 2;
  const radius = 110;
  const numAxes = Math.max(criteria.length, 3);
  const angleStep = (Math.PI * 2) / numAxes;

  // Concentric polygon levels: 25, 50, 75, 100
  const levels = [0.25, 0.5, 0.75, 1.0];

  const getCoordinates = (value: number, axisIndex: number) => {
    const angle = axisIndex * angleStep - Math.PI / 2;
    const r = (value / 100) * radius;
    return {
      x: center + r * Math.cos(angle),
      y: center + r * Math.sin(angle),
    };
  };

  return (
    <div className="relative flex flex-col items-center">
      <svg width={size} height={size} className="overflow-visible">
        {/* Concentric Web Grid */}
        {levels.map((level, lIdx) => {
          const points = criteria.map((_, i) => {
            const { x, y } = getCoordinates(level * 100, i);
            return `${x},${y}`;
          });
          return (
            <polygon
              key={lIdx}
              points={points.join(" ")}
              fill="none"
              stroke="currentColor"
              className="text-border/60"
              strokeWidth={1}
            />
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
              className="text-border/80"
              strokeWidth={1}
            />
          );
        })}

        {/* Polygons for each university project */}
        {projects.map((proj, pIdx) => {
          const color = PALETTE[pIdx % PALETTE.length];
          const points = criteria.map((crit, cIdx) => {
            const val = crit.scores[proj.project_id] || 0;
            const { x, y } = getCoordinates(val, cIdx);
            return `${x},${y}`;
          });

          return (
            <g key={proj.project_id}>
              <polygon
                points={points.join(" ")}
                fill={color.fill}
                stroke={color.stroke}
                strokeWidth={2.5}
                className="transition-all duration-500"
              />
              {/* Vertex Dots */}
              {criteria.map((crit, cIdx) => {
                const val = crit.scores[proj.project_id] || 0;
                const { x, y } = getCoordinates(val, cIdx);
                return (
                  <circle
                    key={cIdx}
                    cx={x}
                    cy={y}
                    r={3.5}
                    fill={color.stroke}
                    stroke="#ffffff"
                    strokeWidth={1.5}
                  />
                );
              })}
            </g>
          );
        })}

        {/* Labels at perimeter */}
        {criteria.map((crit, i) => {
          const { x, y } = getCoordinates(118, i);
          const anchor = x > center + 10 ? "start" : x < center - 10 ? "end" : "middle";
          return (
            <text
              key={i}
              x={x}
              y={y + 3}
              textAnchor={anchor}
              className="fill-muted-foreground font-semibold text-[9px]"
            >
              {crit.criterion_name.split(" ")[0]}
            </text>
          );
        })}
      </svg>
    </div>
  );
}
