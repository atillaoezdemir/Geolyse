"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowRight,
  Award,
  Calendar,
  ChevronDown,
  Layers,
  Plus,
  Scale,
  Search,
  Settings,
  Sparkles,
  Trash2,
  Zap,
  X,
} from "lucide-react";
import Link from "next/link";

import {
  createBenchmarkCluster,
  deleteBenchmarkCluster,
  listBenchmarkClusters,
  listBenchmarkPresets,
} from "@/api/benchmarks";
import type { BenchmarkCluster, BenchmarkPresetTemplate } from "@/api/types";
import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { useResource } from "@/hooks/use-resource";
import { cn } from "@/lib/utils";

export default function BenchmarksHubPage() {
  const { locale } = useParams<{ locale: string }>();
  const router = useRouter();
  const isDe = locale === "de";

  const clustersResource = useResource(listBenchmarkClusters, true, "benchmark-clusters-list");
  const presetsResource = useResource(listBenchmarkPresets, true, "benchmark-presets-list");

  const [clusterToDelete, setClusterToDelete] = useState<BenchmarkCluster | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);
  const [isLaunchingPreset, setIsLaunchingPreset] = useState<string | null>(null);
  const [showPresets, setShowPresets] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");

  const handleDelete = async (cluster: BenchmarkCluster) => {
    setIsDeleting(true);
    try {
      await deleteBenchmarkCluster(cluster.id);
      await clustersResource.reload();
    } finally {
      setIsDeleting(false);
      setClusterToDelete(null);
    }
  };

  const handleQuickLaunchPreset = async (preset: BenchmarkPresetTemplate) => {
    setIsLaunchingPreset(preset.preset_key);
    try {
      const created = await createBenchmarkCluster({
        name: preset.title,
        description: preset.description,
        preset_key: preset.preset_key,
      });
      router.push(`/${locale}/benchmarks/${created.id}`);
    } catch (err) {
      console.error("Failed to launch preset", err);
      setIsLaunchingPreset(null);
    }
  };

  if (clustersResource.isLoading || presetsResource.isLoading || clustersResource.error || presetsResource.error) {
    return (
      <ResourceState
        loading={clustersResource.isLoading || presetsResource.isLoading}
        error={clustersResource.error || presetsResource.error}
        onRetry={() => {
          clustersResource.reload();
          presetsResource.reload();
        }}
      />
    );
  }

  const clusters = clustersResource.data?.clusters || [];
  const presets = presetsResource.data || [];
  const normalizedQuery = searchQuery.trim().toLocaleLowerCase(locale);
  const filteredClusters = normalizedQuery
    ? clusters.filter((cluster) => {
      const clusterText = `${cluster.name} ${cluster.description ?? ""} ${cluster.preset_key ?? ""}`
        .toLocaleLowerCase(locale);
      const memberText = cluster.members
        .map((member) => `${member.name ?? ""} ${member.domain ?? ""}`)
        .join(" ")
        .toLocaleLowerCase(locale);
      return `${clusterText} ${memberText}`.includes(normalizedQuery);
    })
    : clusters;

  return (
    <div className="w-full max-w-full space-y-7 pb-12">
      {/* Delete Confirmation Modal */}
      <ConfirmDialog
        isOpen={Boolean(clusterToDelete)}
        onClose={() => setClusterToDelete(null)}
        onConfirm={() => {
          if (clusterToDelete) void handleDelete(clusterToDelete);
        }}
        isLoading={isDeleting}
        title={isDe ? "Benchmark-Gruppe löschen" : "Delete Benchmark Cluster"}
        description={
          isDe
            ? "Möchten Sie diese Benchmark-Gruppe wirklich löschen? Die einzelnen Universitätsprojekte bleiben dabei unverändert erhalten."
            : "Are you sure you want to delete this benchmark cluster? Individual university projects will not be affected."
        }
        confirmLabel={isDe ? "Löschen" : "Delete"}
        cancelLabel={isDe ? "Abbrechen" : "Cancel"}
        tone="danger"
      />

      {/* Clean Header — matching Projects page */}
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm font-medium text-primary">
            {isDe ? "Multi-Universitäts-Vergleich" : "Multi-University Comparison"}
          </p>
          <h1 className="mt-1 text-3xl font-semibold text-foreground">
            {isDe ? "Benchmark-Cluster" : "Benchmark Clusters"}
          </h1>
          <p className="mt-2 max-w-3xl text-sm text-muted-foreground">
            {isDe
              ? "Vergleichen Sie Hochschulen direkt im Duell. Messen Sie 6D-GEO-Scores, Inhaltskategorien und Kernseiten nebeneinander."
              : "Benchmark university websites side-by-side. Compare 6D GEO criteria, content categories, and pages in a unified leaderboard."}
          </p>
        </div>

        <div className="flex items-center gap-2.5">
          {presets.length > 0 && (
            <button
              type="button"
              onClick={() => setShowPresets((p) => !p)}
              className={cn(
                "inline-flex items-center gap-1.5 rounded-xl border px-3.5 py-2.5 text-xs font-semibold transition cursor-pointer select-none",
                showPresets
                  ? "border-amber-500/40 bg-amber-500/10 text-amber-700 dark:text-amber-400"
                  : "border-border bg-background text-muted-foreground hover:bg-muted hover:text-foreground",
              )}
            >
              <Sparkles size={14} />
              <span>{isDe ? "Vorlagen" : "Presets"}</span>
              <ChevronDown
                size={13}
                className={cn("transition-transform duration-200", showPresets && "rotate-180")}
              />
            </button>
          )}
          <Link
            href={`/${locale}/benchmarks/new`}
            className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2.5 text-sm font-semibold text-primary-foreground hover:opacity-90 shadow-sm transition"
          >
            <Plus size={14} />
            <span>{isDe ? "Neues Cluster" : "New Cluster"}</span>
          </Link>
        </div>
      </header>

      <div className="relative">
        <Search
          size={17}
          aria-hidden="true"
          className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-muted-foreground"
        />
        <input
          type="search"
          value={searchQuery}
          onChange={(event) => setSearchQuery(event.target.value)}
          placeholder={isDe ? "Cluster, Hochschule oder Domain durchsuchen…" : "Search clusters, universities, or domains…"}
          aria-label={isDe ? "Benchmark-Cluster durchsuchen" : "Search benchmark clusters"}
          className="h-11 w-full rounded-2xl border bg-card py-2 pl-11 pr-11 text-sm text-foreground outline-none transition placeholder:text-muted-foreground focus:border-primary focus:ring-4 focus:ring-primary/10"
        />
        {searchQuery && (
          <button
            type="button"
            onClick={() => setSearchQuery("")}
            className="absolute right-3 top-1/2 -translate-y-1/2 rounded-lg p-1.5 text-muted-foreground transition hover:bg-muted hover:text-foreground"
            title={isDe ? "Suche löschen" : "Clear search"}
          >
            <X size={15} />
          </button>
        )}
      </div>

      {/* Collapsible Presets Section */}
      {showPresets && presets.length > 0 && (
        <section className="space-y-3 animate-in fade-in-0 slide-in-from-top-2 duration-200">
          <div className="flex items-center gap-2">
            <Sparkles size={14} className="text-amber-500" />
            <h2 className="text-sm font-semibold text-foreground">
              {isDe ? "Schnellstart-Vorlagen" : "1-Click Presets"}
            </h2>
            <span className="rounded-full bg-amber-500/10 px-2 py-0.5 text-[10px] font-semibold text-amber-700 dark:text-amber-400">
              {presets.length}
            </span>
          </div>

          <div className="grid gap-4 md:grid-cols-3">
            {presets.map((preset) => {
              const isLaunching = isLaunchingPreset === preset.preset_key;
              return (
                <article
                  key={preset.preset_key}
                  className="group flex flex-col justify-between rounded-3xl border bg-card p-5 shadow-sm hover:border-primary/40 hover:shadow-md transition duration-200"
                >
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <span className="rounded-full bg-muted px-2.5 py-0.5 text-[10px] font-semibold text-muted-foreground">
                        {preset.category}
                      </span>
                      <Award size={16} className="text-amber-500 opacity-80" />
                    </div>

                    <div>
                      <h3 className="text-sm font-semibold text-foreground group-hover:text-primary transition-colors">
                        {preset.title}
                      </h3>
                      <p className="mt-1 text-xs text-muted-foreground line-clamp-2 leading-relaxed">
                        {preset.description}
                      </p>
                    </div>

                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {preset.suggested_projects.map((u) => (
                        <span
                          key={u.domain}
                          className={cn(
                            "inline-flex items-center gap-1 rounded-full border px-2 py-0.5 text-[10px] font-medium",
                            u.role === "primary"
                              ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 font-semibold"
                              : "border-border bg-background text-muted-foreground",
                          )}
                        >
                          {u.role === "primary" && <span className="size-1.5 rounded-full bg-emerald-500" />}
                          {u.domain}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="pt-4 mt-4 border-t">
                    <button
                      type="button"
                      disabled={isLaunching}
                      onClick={() => void handleQuickLaunchPreset(preset)}
                      className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-primary/10 border border-primary/20 py-2.5 text-xs font-semibold text-primary hover:bg-primary hover:text-primary-foreground transition disabled:opacity-50 cursor-pointer shadow-sm"
                    >
                      <Zap size={13} className="fill-current" />
                      <span>
                        {isLaunching
                          ? isDe ? "Wird erstellt…" : "Launching…"
                          : isDe ? "Cluster starten" : "Launch Benchmark"}
                      </span>
                    </button>
                  </div>
                </article>
              );
            })}
          </div>
        </section>
      )}

      {/* Active Benchmark Clusters */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Layers size={15} className="text-primary" />
            <h2 className="text-sm font-semibold text-foreground">
              {isDe ? "Aktive Cluster" : "Active Clusters"}
            </h2>
            <span className="rounded-full bg-primary/10 px-2 py-0.5 text-[10px] font-semibold text-primary">
              {filteredClusters.length}
            </span>
            {normalizedQuery && (
              <span className="text-xs text-muted-foreground">{isDe ? `von ${clusters.length}` : `of ${clusters.length}`}</span>
            )}
          </div>
        </div>

        {filteredClusters.length ? (
          <div className="grid gap-4 lg:grid-cols-2">
            {filteredClusters.map((cluster) => {
              const primaryCount = cluster.members.filter((m) => m.role === "primary").length;
              const competitorCount = cluster.members.length - primaryCount;
              return (
                <article
                  key={cluster.id}
                  className="rounded-3xl border bg-card p-6 shadow-sm flex flex-col justify-between space-y-4 transition hover:border-primary/30 hover:shadow-md"
                >
                  <div className="space-y-4">
                    <div className="flex items-start justify-between gap-4">
                      <div className="min-w-0 flex-1 space-y-1">
                        <h3 className="text-lg font-semibold text-foreground tracking-tight truncate">
                          {cluster.name}
                        </h3>
                        {cluster.description && (
                          <p className="text-xs text-muted-foreground line-clamp-2">
                            {cluster.description}
                          </p>
                        )}
                      </div>
                      <button
                        type="button"
                        onClick={() => setClusterToDelete(cluster)}
                        className="rounded-xl p-1.5 text-muted-foreground/60 hover:bg-destructive/10 hover:text-destructive transition cursor-pointer"
                        title={isDe ? "Cluster löschen" : "Delete cluster"}
                      >
                        <Trash2 size={15} />
                      </button>
                    </div>

                    {/* Stats Row */}
                    <div className="grid grid-cols-3 gap-3 rounded-2xl bg-muted/50 p-4 text-sm">
                      <div>
                        <p className="text-xs text-muted-foreground">{isDe ? "Mitglieder" : "Members"}</p>
                        <p className="mt-1 font-bold text-foreground tabular-nums">{cluster.members.length}</p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">{isDe ? "Haupt" : "Primary"}</p>
                        <p className="mt-1 font-bold text-emerald-600 dark:text-emerald-400 tabular-nums">{primaryCount}</p>
                      </div>
                      <div>
                        <p className="text-xs text-muted-foreground">{isDe ? "Mitbewerber" : "Competitors"}</p>
                        <p className="mt-1 font-bold text-foreground tabular-nums">{competitorCount}</p>
                      </div>
                    </div>

                    {/* Member Chips */}
                    <div className="flex flex-wrap gap-1.5">
                      {cluster.members.map((m) => (
                        <span
                          key={m.project_id}
                          className={cn(
                            "inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[10px] font-medium",
                            m.role === "primary"
                              ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 font-semibold"
                              : "border-border bg-background text-muted-foreground",
                          )}
                        >
                          <span className={cn(
                            "size-1.5 rounded-full shrink-0",
                            m.role === "primary" ? "bg-emerald-500" : "bg-muted-foreground/50",
                          )} />
                          <span className="truncate max-w-[140px]">{m.name || m.domain}</span>
                        </span>
                      ))}
                    </div>
                  </div>

                  {/* Card Footer */}
                  <div className="flex items-center justify-between border-t pt-4">
                    <div className="flex min-w-0 items-center gap-3 text-xs text-muted-foreground">
                      <span className="inline-flex items-center gap-1.5 whitespace-nowrap">
                        <Calendar size={13} />
                        <span>{formatTimestamp(cluster.created_at, locale)}</span>
                      </span>
                      <Link
                        href={`/${locale}/benchmarks/${cluster.id}/settings`}
                        className="inline-flex items-center gap-1 text-xs font-semibold text-muted-foreground transition hover:text-foreground"
                      >
                        <Settings size={14} />
                        <span>{isDe ? "Einstellungen" : "Settings"}</span>
                      </Link>
                    </div>
                    <Link
                      href={`/${locale}/benchmarks/${cluster.id}`}
                      className="inline-flex items-center gap-1.5 text-sm font-semibold text-primary hover:underline"
                    >
                      {isDe ? "Vergleich öffnen" : "View Comparison"}
                      <ArrowRight size={14} />
                    </Link>
                  </div>
                </article>
              );
            })}
          </div>
        ) : normalizedQuery ? (
          <div className="rounded-3xl border border-dashed bg-card p-12 text-center shadow-sm">
            <Search size={24} className="mx-auto text-muted-foreground" />
            <h3 className="mt-3 text-base font-semibold text-foreground">
              {isDe ? "Keine passenden Cluster gefunden" : "No matching clusters found"}
            </h3>
            <p className="mx-auto mt-1 max-w-md text-xs text-muted-foreground">
              {isDe ? "Versuchen Sie es mit einem Cluster-, Hochschul- oder Domainnamen." : "Try a cluster, university, or domain name."}
            </p>
          </div>
        ) : (
          <div className="p-16 text-center rounded-3xl border bg-card shadow-sm space-y-3">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-muted text-muted-foreground">
              <Scale size={24} />
            </div>
            <h3 className="text-base font-semibold text-foreground">
              {isDe ? "Noch keine Benchmark-Cluster" : "No benchmark clusters yet"}
            </h3>
            <p className="max-w-md mx-auto text-xs text-muted-foreground">
              {isDe
                ? "Starten Sie mit einer der Vorlagen oder erstellen Sie eine individuelle Vergleichsgruppe."
                : "Get started with a preset template or create a custom comparison cluster."}
            </p>
          </div>
        )}
      </section>
    </div>
  );
}
