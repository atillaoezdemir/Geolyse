"use client";

import React from "react";
import Link from "next/link";
import { ArrowRight, Plus, Scale } from "lucide-react";
import { WorkspaceContextData } from "../../../types";
import { BenchmarkCluster } from "@/api/types";

export function BenchmarkSummaryWidget({ context }: { context: WorkspaceContextData }) {
  const { benchmarks, benchmarksLoading, benchmarksError, locale, onRetryBenchmarks } = context;
  const isDe = locale === "de";

  return (
    <article className="overflow-hidden h-full w-full flex flex-col justify-between">
      <div className="flex flex-wrap items-start justify-between gap-3 p-4 pb-3 shrink-0">
        <div className="flex items-center gap-2.5">
          <span className="flex size-8 items-center justify-center rounded-xl bg-primary/10 text-primary">
            <Scale size={16} />
          </span>
          <div>
            <h2 className="text-base font-bold tracking-tight text-foreground">
              {isDe ? "Benchmark-Cluster Übersicht" : "Benchmark Clusters"}
            </h2>
            <p className="text-xs text-muted-foreground">
              {isDe ? "Vergleichsgruppen und Konkurrenzanalyse" : "Multi-university comparisons and competitor clusters"}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          {benchmarks ? (
            <span className="rounded-full bg-primary/10 px-2.5 py-0.5 text-xs font-semibold text-primary">
              {benchmarks.length} {isDe ? "Cluster" : "Clusters"}
            </span>
          ) : null}
          <Link
            href={`/${locale}/benchmarks/new`}
            className="inline-flex items-center gap-1.5 rounded-xl bg-primary px-3 py-1.5 text-xs font-semibold text-primary-foreground hover:opacity-90 transition shadow-xs"
          >
            <Plus size={13} />
            <span>{isDe ? "Neuer Benchmark" : "New Benchmark"}</span>
          </Link>
        </div>
      </div>

      <div className="flex-1 min-h-0 h-full overflow-y-auto border-t bg-muted/[0.08] p-4">
        {benchmarksLoading ? (
          <div className="flex min-h-24 items-center justify-center rounded-2xl border border-dashed text-xs text-muted-foreground">
            {isDe ? "Cluster werden geladen…" : "Loading clusters…"}
          </div>
        ) : benchmarksError ? (
          <div className="flex min-h-24 flex-col items-center justify-center rounded-2xl border border-destructive/25 bg-destructive/5 p-4 text-center">
            <p className="text-xs text-destructive font-medium">{benchmarksError}</p>
            <button
              type="button"
              onClick={onRetryBenchmarks}
              className="mt-2 rounded-lg border bg-background px-3 py-1 text-xs font-semibold hover:border-primary/40 cursor-pointer"
            >
              {isDe ? "Erneut versuchen" : "Retry"}
            </button>
          </div>
        ) : benchmarks?.length ? (
          <div
            className={
              benchmarks.length === 1
                ? "grid grid-cols-1 auto-rows-fr"
                : "grid grid-cols-1 gap-3 auto-rows-fr sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4"
            }
          >
            {benchmarks.map((cluster) => (
              <BenchmarkClusterCard cluster={cluster} locale={locale} key={cluster.id} />
            ))}
          </div>
        ) : (
          <div className="flex min-h-24 flex-col items-center justify-center rounded-2xl border border-dashed p-4 text-center">
            <p className="text-xs font-semibold text-foreground">
              {isDe ? "Noch keine Benchmark-Cluster" : "No benchmark clusters yet"}
            </p>
            <p className="text-[11px] text-muted-foreground mt-0.5">
              {isDe
                ? "Erstellen Sie ein Cluster, um Ihre GEO-Scores mit Mitbewerbern zu vergleichen."
                : "Create a benchmark cluster to compare your institution against competitors."}
            </p>
          </div>
        )}
      </div>
    </article>
  );
}

function BenchmarkClusterCard({ cluster, locale }: { cluster: BenchmarkCluster; locale: string }) {
  const isDe = locale === "de";
  const primaryCount = cluster.members.filter((m) => m.role === "primary").length;
  const competitorCount = cluster.members.length - primaryCount;

  return (
    <Link
      href={`/${locale}/benchmarks/${cluster.id}`}
      className="group rounded-2xl border bg-card p-4 transition hover:border-primary/50 hover:shadow-md flex flex-col justify-between h-full min-w-0"
    >
      <div>
        <div className="flex items-start justify-between gap-2">
          <div className="min-w-0 flex-1">
            <p className="truncate text-xs font-bold text-foreground group-hover:text-primary transition-colors">
              {cluster.name}
            </p>
            <p className="text-[11px] text-muted-foreground line-clamp-2 mt-0.5">
              {cluster.description || (isDe ? "Vergleichende Benchmark-Gruppe" : "Comparative benchmark cluster")}
            </p>
          </div>
          <ArrowRight size={14} className="text-muted-foreground group-hover:text-primary transition-transform group-hover:translate-x-0.5 shrink-0 mt-0.5" />
        </div>
      </div>

      <div className="mt-4 pt-3 border-t border-border/60 flex flex-wrap gap-1.5 text-[10px] font-semibold">
        <span className="rounded-full bg-primary/10 px-2 py-0.5 text-primary">
          {cluster.members.length} {isDe ? "Mitglieder" : "Members"}
        </span>
        <span className="rounded-full bg-muted px-2 py-0.5 text-muted-foreground">
          {primaryCount} {isDe ? "Haupt" : "Primary"}
        </span>
        <span className="rounded-full bg-muted px-2 py-0.5 text-muted-foreground">
          {competitorCount} {isDe ? "Mitbewerber" : "Competitors"}
        </span>
      </div>
    </Link>
  );
}
