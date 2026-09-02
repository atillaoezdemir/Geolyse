"use client";

import { useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowRight,
  Award,
  Building2,
  Calendar,
  Layers,
  Plus,
  Scale,
  Sparkles,
  Trash2,
  Zap,
} from "lucide-react";
import Link from "next/link";

import {
  createBenchmarkCluster,
  deleteBenchmarkCluster,
  listBenchmarkClusters,
  listBenchmarkPresets,
} from "@/api/benchmarks";
import type { BenchmarkCluster, BenchmarkPresetTemplate } from "@/api/types";
import { ResourceState } from "@/components/project/resource-state";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { useResource } from "@/hooks/use-resource";
import { cn } from "@/lib/utils";

export default function BenchmarksHubPage() {
  const { locale } = useParams<{ locale: string }>();
  const router = useRouter();
  const isDe = locale === "de";

  const clustersResource = useResource(listBenchmarkClusters, true);
  const presetsResource = useResource(listBenchmarkPresets, true);

  const [clusterToDelete, setClusterToDelete] = useState<BenchmarkCluster | null>(null);
  const [isDeleting, setIsDeleting] = useState(false);
  const [isLaunchingPreset, setIsLaunchingPreset] = useState<string | null>(null);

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

  return (
    <div className="w-full max-w-full space-y-8 pb-12">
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

      {/* Hero Header Banner */}
      <header className="rounded-3xl border bg-card p-6 shadow-sm md:p-8">
        <div className="flex flex-wrap items-start justify-between gap-5">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full bg-primary/10 px-3 py-1 text-xs font-semibold text-primary">
              <Scale size={13} />
              <span>{isDe ? "Multi-Universitäts-Vergleich" : "Multi-University GEO Benchmarks"}</span>
            </div>
            <h1 className="mt-2 text-3xl font-bold tracking-tight text-foreground">
              {isDe ? "Benchmark-Cluster" : "Benchmark Clusters"}
            </h1>
            <p className="mt-2 max-w-3xl text-sm leading-relaxed text-muted-foreground">
              {isDe
                ? "Vergleichen Sie Hochschulen direkt im direkten Duell. Messen Sie 6D-GEO-Scores, Inhaltskategorien und amtierende Kernseiten nebeneinander."
                : "Benchmark university websites side-by-side. Compare 6D GEO criteria, content categories, and equivalent degree program pages in a unified executive leaderboard."}
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <Link
              href={`/${locale}/benchmarks/new`}
              className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2.5 text-xs font-semibold text-primary-foreground shadow-sm hover:opacity-90 transition"
            >
              <Plus size={14} />
              <span>{isDe ? "Neues Benchmark-Cluster" : "New Benchmark Cluster"}</span>
            </Link>
          </div>
        </div>
      </header>

      {/* 1-Click University Presets Section */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="space-y-0.5">
            <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
              <Sparkles size={16} className="text-primary" />
              <span>{isDe ? "Schnellstart-Vorlagen (Presets)" : "1-Click Handover Presets"}</span>
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Vorkonfigurierte Hochschul-Vergleiche mit einem Klick initialisieren."
                : "Pre-configured university benchmarks ready to run in one click."}
            </p>
          </div>
        </div>

        <div className="grid gap-4 md:grid-cols-3">
          {presets.map((preset) => {
            const isLaunching = isLaunchingPreset === preset.preset_key;
            return (
              <div
                key={preset.preset_key}
                className="group relative flex flex-col justify-between rounded-2xl border bg-card p-5 shadow-sm hover:border-primary/40 hover:shadow-md transition duration-200"
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <span className="rounded-md bg-muted px-2 py-0.5 text-[11px] font-semibold text-muted-foreground">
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

                  {/* University Members preview */}
                  <div className="space-y-1.5 pt-1">
                    <p className="text-[11px] font-medium text-foreground/80">
                      {isDe ? "Verglichene Hochschulen:" : "Compared Universities:"}
                    </p>
                    <div className="flex flex-wrap gap-1.5">
                      {preset.suggested_projects.map((u) => (
                        <span
                          key={u.domain}
                          className={cn(
                            "rounded-md border px-2 py-0.5 text-[10px] font-medium",
                            u.role === "primary"
                              ? "border-primary/40 bg-primary/10 text-primary font-semibold"
                              : "border-border bg-background text-muted-foreground",
                          )}
                        >
                          {u.role === "primary" ? "⭐ " : ""}
                          {u.domain}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="pt-5 border-t mt-4 flex items-center justify-between">
                  <button
                    type="button"
                    disabled={isLaunching}
                    onClick={() => void handleQuickLaunchPreset(preset)}
                    className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-primary/10 border border-primary/20 py-2 text-xs font-semibold text-primary hover:bg-primary hover:text-primary-foreground transition disabled:opacity-50 cursor-pointer shadow-sm"
                  >
                    <Zap size={13} className="fill-current" />
                    <span>
                      {isLaunching
                        ? isDe
                          ? "Wird erstellt…"
                          : "Launching…"
                        : isDe
                          ? "Cluster sofort starten"
                          : "Launch Benchmark"}
                    </span>
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* Active Benchmark Clusters List */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="space-y-0.5">
            <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
              <Layers size={16} className="text-primary" />
              <span>{isDe ? "Aktive Benchmark-Cluster" : "Active Benchmark Clusters"}</span>
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Bestehende Gruppen und vergleichende Leaderboard-Analysen."
                : "Configured multi-university benchmark workspaces and reports."}
            </p>
          </div>
          <span className="text-xs font-medium text-muted-foreground">
            {clusters.length} {isDe ? "Cluster konfiguriert" : "Clusters"}
          </span>
        </div>

        {clusters.length ? (
          <div className="grid gap-4 md:grid-cols-2">
            {clusters.map((cluster) => {
              return (
                <article
                  key={cluster.id}
                  className="rounded-3xl border bg-card p-6 shadow-sm hover:border-border/80 transition space-y-4"
                >
                  <div className="flex items-start justify-between gap-4">
                    <div className="space-y-1">
                      <h3 className="text-base font-semibold text-foreground">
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
                      className="rounded-lg p-1.5 text-muted-foreground hover:bg-destructive/10 hover:text-destructive transition cursor-pointer"
                      title={isDe ? "Cluster löschen" : "Delete cluster"}
                    >
                      <Trash2 size={15} />
                    </button>
                  </div>

                  {/* University Members List */}
                  <div className="rounded-2xl border bg-muted/20 p-4 space-y-2">
                    <div className="flex items-center justify-between text-xs font-semibold text-foreground">
                      <span className="flex items-center gap-1.5 text-primary">
                        <Building2 size={13} />
                        <span>{isDe ? "Verglichene Hochschulen:" : "Compared Members:"}</span>
                      </span>
                      <span className="text-[11px] text-muted-foreground">
                        {cluster.members.length} {isDe ? "Hochschulen" : "Universities"}
                      </span>
                    </div>

                    <div className="space-y-1.5 pt-1">
                      {cluster.members.map((m) => (
                        <div
                          key={m.project_id}
                          className="flex items-center justify-between text-xs rounded-xl bg-background border px-3 py-1.5"
                        >
                          <div className="flex items-center gap-2 min-w-0">
                            {m.role === "primary" ? (
                              <span className="rounded-md bg-emerald-500/10 text-emerald-700 dark:text-emerald-300 px-1.5 py-0.5 text-[10px] font-bold shrink-0">
                                {isDe ? "Hauptprojekt" : "Primary"}
                              </span>
                            ) : (
                              <span className="rounded-md bg-muted text-muted-foreground px-1.5 py-0.5 text-[10px] font-medium shrink-0">
                                {isDe ? "Mitbewerber" : "Competitor"}
                              </span>
                            )}
                            <span className="font-semibold text-foreground truncate">{m.name}</span>
                          </div>
                          <span className="text-[11px] text-muted-foreground font-mono shrink-0 ml-2">
                            {m.domain}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>

                  {/* Card Footer Link */}
                  <div className="pt-2 flex items-center justify-between">
                    <span className="text-[11px] text-muted-foreground flex items-center gap-1">
                      <Calendar size={12} />
                      <span>{new Date(cluster.created_at).toLocaleDateString(locale)}</span>
                    </span>

                    <Link
                      href={`/${locale}/benchmarks/${cluster.id}`}
                      className="inline-flex items-center gap-1.5 rounded-xl bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground hover:opacity-90 shadow-sm transition"
                    >
                      <span>{isDe ? "Benchmark-Bericht öffnen" : "View Comparison"}</span>
                      <ArrowRight size={13} />
                    </Link>
                  </div>
                </article>
              );
            })}
          </div>
        ) : (
          <div className="p-16 text-center rounded-3xl border bg-card shadow-sm space-y-3">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-muted text-muted-foreground">
              <Scale size={24} />
            </div>
            <h3 className="text-base font-semibold text-foreground">
              {isDe ? "Noch keine Benchmark-Cluster vorhanden" : "No benchmark clusters created yet"}
            </h3>
            <p className="max-w-md mx-auto text-xs text-muted-foreground">
              {isDe
                ? "Starten Sie mit einer der obigen Vorlagen oder erstellen Sie eine individuelle Vergleichsgruppe."
                : "Get started by launching one of the 1-click presets above or create a custom comparison cluster."}
            </p>
          </div>
        )}
      </section>
    </div>
  );
}
