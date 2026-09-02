"use client";

import { FormEvent, useMemo, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowLeft,
  Award,
  Building2,
  Layers,
  Plus,
  Scale,
  Sparkles,
  Zap,
} from "lucide-react";
import Link from "next/link";

import {
  createBenchmarkCluster,
  listBenchmarkPresets,
} from "@/api/benchmarks";
import { createProject, listProjects } from "@/api/projects";
import { ResourceState } from "@/components/project/resource-state";
import { useResource } from "@/hooks/use-resource";
import { cn } from "@/lib/utils";

export default function NewBenchmarkPage() {
  const { locale } = useParams<{ locale: string }>();
  const router = useRouter();
  const isDe = locale === "de";

  const presetsResource = useResource(listBenchmarkPresets, true);
  const projectsResource = useResource(listProjects, true);

  const [mode, setMode] = useState<"preset" | "custom">("preset");
  const [selectedPresetKey, setSelectedPresetKey] = useState<string>("bavaria_cs");

  // Custom mode state
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [primaryProjectId, setPrimaryProjectId] = useState<string>("");
  const [competitorProjectIds, setCompetitorProjectIds] = useState<string[]>([]);

  // Create inline competitor state
  const [showAddCompetitorModal, setShowAddCompetitorModal] = useState(false);
  const [newUniName, setNewUniName] = useState("");
  const [newUniUrl, setNewUniUrl] = useState("");
  const [isCreatingUni, setIsCreatingUni] = useState(false);

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const allProjects = useMemo(() => projectsResource.data || [], [projectsResource.data]);
  const presets = useMemo(() => presetsResource.data || [], [presetsResource.data]);

  const effectivePrimaryProjectId = primaryProjectId || (allProjects[0]?.id ?? "");

  const toggleCompetitor = (projId: string) => {
    setCompetitorProjectIds((prev) =>
      prev.includes(projId) ? prev.filter((id) => id !== projId) : [...prev, projId],
    );
  };

  const handleCreateInlineUniversity = async (e: FormEvent) => {
    e.preventDefault();
    if (!newUniName || !newUniUrl) return;

    setIsCreatingUni(true);
    try {
      const proj = await createProject({
        name: newUniName.trim(),
        website_url: newUniUrl.trim(),
        max_urls: 100,
        max_depth: 3,
        max_pdfs: 10,
        max_pdfs_per_page: 3,
      });
      await projectsResource.reload();
      setCompetitorProjectIds((prev) => [...prev, proj.id]);
      setNewUniName("");
      setNewUniUrl("");
      setShowAddCompetitorModal(false);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create university project");
    } finally {
      setIsCreatingUni(false);
    }
  };

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError(null);

    try {
      if (mode === "preset") {
        const preset = presets.find((p) => p.preset_key === selectedPresetKey);
        if (!preset) throw new Error("Preset not found");
        const cluster = await createBenchmarkCluster({
          name: preset.title,
          description: preset.description,
          preset_key: preset.preset_key,
        });
        router.push(`/${locale}/benchmarks/${cluster.id}`);
      } else {
        if (!name.trim()) throw new Error(isDe ? "Bitte geben Sie einen Namen ein." : "Please enter a cluster name.");
        if (!effectivePrimaryProjectId) throw new Error(isDe ? "Bitte wählen Sie das Hauptprojekt aus." : "Please select a primary project.");
        if (!competitorProjectIds.length) throw new Error(isDe ? "Bitte wählen Sie mindestens 1 Mitbewerber aus." : "Please select at least 1 competitor university.");

        const projectConfigs = [
          { project_id: effectivePrimaryProjectId, role: "primary" as const, sort_order: 0 },
          ...competitorProjectIds.map((id, idx) => ({
            project_id: id,
            role: "competitor" as const,
            sort_order: idx + 1,
          })),
        ];

        const cluster = await createBenchmarkCluster({
          name: name.trim(),
          description: description.trim() || undefined,
          projects: projectConfigs,
        });
        router.push(`/${locale}/benchmarks/${cluster.id}`);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create benchmark cluster");
      setIsSubmitting(false);
    }
  };

  if (presetsResource.isLoading || projectsResource.isLoading || presetsResource.error || projectsResource.error) {
    return (
      <ResourceState
        loading={presetsResource.isLoading || projectsResource.isLoading}
        error={presetsResource.error || projectsResource.error}
        onRetry={() => {
          presetsResource.reload();
          projectsResource.reload();
        }}
      />
    );
  }

  return (
    <div className="mx-auto max-w-4xl space-y-7 pb-12">
      {/* Header */}
      <header className="space-y-3">
        <Link
          href={`/${locale}/benchmarks`}
          className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground transition"
        >
          <ArrowLeft size={16} />
          <span>{isDe ? "Zurück zu Benchmarks" : "Back to benchmarks"}</span>
        </Link>
        <h1 className="text-3xl font-bold tracking-tight text-foreground">
          {isDe ? "Neues Benchmark-Cluster erstellen" : "Create Benchmark Cluster"}
        </h1>
        <p className="text-sm text-muted-foreground">
          {isDe
            ? "Vergleichen Sie Ihre Hochschule direkt mit regionalen oder thematischen Mitbewerbern."
            : "Set up a multi-university benchmark study to compare GEO scorecards, criteria, and core program pages."}
        </p>
      </header>

      {/* Mode Selector Tabs */}
      <div className="grid grid-cols-2 gap-3 rounded-2xl border bg-muted/30 p-1.5">
        <button
          type="button"
          onClick={() => setMode("preset")}
          className={cn(
            "flex items-center justify-center gap-2 rounded-xl py-3 text-xs font-semibold transition cursor-pointer",
            mode === "preset"
              ? "bg-card text-foreground shadow-sm border border-border"
              : "text-muted-foreground hover:text-foreground",
          )}
        >
          <Sparkles size={15} className="text-primary" />
          <span>{isDe ? "Vorkonfigurierte Vorlage (1-Click)" : "1-Click Preset Template"}</span>
        </button>

        <button
          type="button"
          onClick={() => setMode("custom")}
          className={cn(
            "flex items-center justify-center gap-2 rounded-xl py-3 text-xs font-semibold transition cursor-pointer",
            mode === "custom"
              ? "bg-card text-foreground shadow-sm border border-border"
              : "text-muted-foreground hover:text-foreground",
          )}
        >
          <Layers size={15} className="text-primary" />
          <span>{isDe ? "Individuelles Cluster zusammenstellen" : "Custom Multi-Project Cluster"}</span>
        </button>
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Preset Mode Form */}
        {mode === "preset" && (
          <section className="rounded-3xl border bg-card p-6 shadow-sm space-y-4">
            <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
              <Award size={16} className="text-primary" />
              <span>{isDe ? "Wählen Sie eine Benchmark-Vorlage:" : "Select a Benchmark Preset:"}</span>
            </h2>

            <div className="grid gap-3 sm:grid-cols-1">
              {presets.map((preset) => {
                const isSelected = selectedPresetKey === preset.preset_key;
                return (
                  <label
                    key={preset.preset_key}
                    onClick={() => setSelectedPresetKey(preset.preset_key)}
                    className={cn(
                      "flex items-start gap-4 rounded-2xl border p-5 cursor-pointer transition",
                      isSelected
                        ? "border-primary bg-primary/5 ring-1 ring-primary"
                        : "border-border hover:bg-muted/20",
                    )}
                  >
                    <input
                      type="radio"
                      name="preset"
                      checked={isSelected}
                      onChange={() => setSelectedPresetKey(preset.preset_key)}
                      className="mt-1 size-4 accent-primary"
                    />
                    <div className="space-y-1.5 min-w-0 flex-1">
                      <div className="flex items-center justify-between">
                        <span className="text-sm font-semibold text-foreground">{preset.title}</span>
                        <span className="rounded-md bg-muted px-2 py-0.5 text-[10px] font-semibold text-muted-foreground">
                          {preset.category}
                        </span>
                      </div>
                      <p className="text-xs text-muted-foreground">{preset.description}</p>

                      <div className="flex flex-wrap gap-1.5 pt-2">
                        {preset.suggested_projects.map((u) => (
                          <span
                            key={u.domain}
                            className={cn(
                              "rounded-md border px-2 py-0.5 text-[10px] font-medium",
                              u.role === "primary"
                                ? "border-primary/40 bg-primary/10 text-primary font-bold"
                                : "border-border bg-background text-muted-foreground",
                            )}
                          >
                            {u.role === "primary" ? "⭐ " : ""}
                            {u.name} ({u.domain})
                          </span>
                        ))}
                      </div>
                    </div>
                  </label>
                );
              })}
            </div>
          </section>
        )}

        {/* Custom Mode Form */}
        {mode === "custom" && (
          <div className="space-y-6">
            {/* Identity */}
            <section className="rounded-3xl border bg-card p-6 shadow-sm space-y-4">
              <h2 className="text-base font-semibold text-foreground">
                {isDe ? "1. Cluster-Identität" : "1. Cluster Details"}
              </h2>
              <div className="grid gap-4 sm:grid-cols-2">
                <label className="grid gap-2 text-xs font-semibold text-foreground">
                  <span>{isDe ? "Cluster-Name *" : "Cluster Name *"}</span>
                  <input
                    required
                    value={name}
                    placeholder={isDe ? "z.B. Bayern Informatik Benchmark" : "e.g. Bavaria CS Benchmark"}
                    onChange={(e) => setName(e.target.value)}
                    className="w-full rounded-xl border bg-background px-3.5 py-2.5 text-sm font-normal focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                  />
                </label>
                <label className="grid gap-2 text-xs font-semibold text-foreground">
                  <span>{isDe ? "Beschreibung (Optional)" : "Description (Optional)"}</span>
                  <input
                    value={description}
                    placeholder={isDe ? "Ziel des Vergleiches..." : "Objective of this benchmark..."}
                    onChange={(e) => setDescription(e.target.value)}
                    className="w-full rounded-xl border bg-background px-3.5 py-2.5 text-sm font-normal focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary"
                  />
                </label>
              </div>
            </section>

            {/* Primary Project Picker */}
            <section className="rounded-3xl border bg-card p-6 shadow-sm space-y-4">
              <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
                <Building2 size={16} className="text-primary" />
                <span>{isDe ? "2. Hauptprojekt (Ihre Hochschule) *" : "2. Primary Project (Your Institution) *"}</span>
              </h2>
              <p className="text-xs text-muted-foreground">
                {isDe
                  ? "Wählen Sie das primäre Projekt, das als Basis für alle 1-e-1 Vergleiche dient."
                  : "Select your primary university project that will anchor all 1-to-1 page and score comparisons."}
              </p>

              <div className="grid gap-2 sm:grid-cols-2">
                {allProjects.map((p) => {
                  const isPrimary = effectivePrimaryProjectId === p.id;
                  return (
                    <label
                      key={p.id}
                      onClick={() => {
                        setPrimaryProjectId(p.id);
                        setCompetitorProjectIds((prev) => prev.filter((id) => id !== p.id));
                      }}
                      className={cn(
                        "flex items-center gap-3 rounded-2xl border p-4 cursor-pointer transition",
                        isPrimary
                          ? "border-emerald-500 bg-emerald-500/10 ring-1 ring-emerald-500"
                          : "border-border hover:bg-muted/20",
                      )}
                    >
                      <input
                        type="radio"
                        name="primary_project"
                        checked={isPrimary}
                        onChange={() => {
                          setPrimaryProjectId(p.id);
                          setCompetitorProjectIds((prev) => prev.filter((id) => id !== p.id));
                        }}
                        className="size-4 accent-emerald-600"
                      />
                      <div className="min-w-0 flex-1">
                        <p className="text-xs font-semibold text-foreground truncate">{p.name}</p>
                        <p className="text-[11px] text-muted-foreground font-mono truncate">{p.domain}</p>
                      </div>
                    </label>
                  );
                })}
              </div>
            </section>

            {/* Competitor Projects Picker */}
            <section className="rounded-3xl border bg-card p-6 shadow-sm space-y-4">
              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
                    <Scale size={16} className="text-primary" />
                    <span>{isDe ? "3. Mitbewerber-Hochschulen *" : "3. Competitor Universities *"}</span>
                  </h2>
                  <p className="text-xs text-muted-foreground">
                    {isDe
                      ? "Wählen Sie 1 bis 3 Mitbewerber aus bestehenden Projekten oder legen Sie eine neue an."
                      : "Select 1 to 3 competitor universities from your projects or add a new one."}
                  </p>
                </div>

                <button
                  type="button"
                  onClick={() => setShowAddCompetitorModal(!showAddCompetitorModal)}
                  className="inline-flex items-center gap-1.5 rounded-xl border bg-background px-3 py-1.5 text-xs font-semibold text-foreground hover:bg-muted transition cursor-pointer"
                >
                  <Plus size={13} />
                  <span>{isDe ? "Neue Hochschule hinzufügen" : "Add Competitor URL"}</span>
                </button>
              </div>

              {/* Inline Add Competitor Drawer */}
              {showAddCompetitorModal && (
                <div className="rounded-2xl border border-primary/30 bg-primary/5 p-4 space-y-3">
                  <h3 className="text-xs font-semibold text-foreground">
                    {isDe ? "Neue Mitbewerber-Hochschule anlegen" : "Add New Competitor University"}
                  </h3>
                  <div className="grid gap-3 sm:grid-cols-2">
                    <input
                      placeholder={isDe ? "Name (z.B. TU München Informatics)" : "Name (e.g. TUM Informatics)"}
                      value={newUniName}
                      onChange={(e) => setNewUniName(e.target.value)}
                      className="rounded-xl border bg-background px-3 py-2 text-xs focus:outline-none focus:ring-1 focus:ring-primary"
                    />
                    <input
                      type="url"
                      placeholder="https://www.in.tum.de"
                      value={newUniUrl}
                      onChange={(e) => setNewUniUrl(e.target.value)}
                      className="rounded-xl border bg-background px-3 py-2 text-xs focus:outline-none focus:ring-1 focus:ring-primary"
                    />
                  </div>
                  <div className="flex justify-end gap-2 pt-1">
                    <button
                      type="button"
                      onClick={() => setShowAddCompetitorModal(false)}
                      className="rounded-lg border px-3 py-1.5 text-xs font-medium text-muted-foreground hover:bg-muted"
                    >
                      {isDe ? "Abbrechen" : "Cancel"}
                    </button>
                    <button
                      type="button"
                      disabled={isCreatingUni || !newUniName || !newUniUrl}
                      onClick={(e) => void handleCreateInlineUniversity(e)}
                      className="inline-flex items-center gap-1.5 rounded-lg bg-primary px-3 py-1.5 text-xs font-semibold text-primary-foreground hover:opacity-90 disabled:opacity-50"
                    >
                      <Plus size={13} />
                      <span>{isCreatingUni ? (isDe ? "Wird angelegt…" : "Creating…") : (isDe ? "Hinzufügen" : "Add")}</span>
                    </button>
                  </div>
                </div>
              )}

              <div className="grid gap-2 sm:grid-cols-2">
                {allProjects
                  .filter((p) => p.id !== effectivePrimaryProjectId)
                  .map((p) => {
                    const isSelected = competitorProjectIds.includes(p.id);
                    return (
                      <label
                        key={p.id}
                        onClick={() => toggleCompetitor(p.id)}
                        className={cn(
                          "flex items-center gap-3 rounded-2xl border p-4 cursor-pointer transition",
                          isSelected
                            ? "border-primary bg-primary/10 ring-1 ring-primary"
                            : "border-border hover:bg-muted/20",
                        )}
                      >
                        <input
                          type="checkbox"
                          checked={isSelected}
                          onChange={() => toggleCompetitor(p.id)}
                          className="size-4 accent-primary"
                        />
                        <div className="min-w-0 flex-1">
                          <p className="text-xs font-semibold text-foreground truncate">{p.name}</p>
                          <p className="text-[11px] text-muted-foreground font-mono truncate">{p.domain}</p>
                        </div>
                      </label>
                    );
                  })}
              </div>
            </section>
          </div>
        )}

        {error && (
          <div role="alert" className="rounded-2xl border border-destructive/30 bg-destructive/10 p-4 text-xs font-semibold text-destructive">
            {error}
          </div>
        )}

        {/* Footer Actions */}
        <footer className="flex items-center justify-end gap-3 border-t pt-5">
          <Link
            href={`/${locale}/benchmarks`}
            className="rounded-xl border px-4 py-2.5 text-xs font-semibold text-muted-foreground hover:bg-muted"
          >
            {isDe ? "Abbrechen" : "Cancel"}
          </Link>

          <button
            type="submit"
            disabled={isSubmitting}
            className="inline-flex items-center gap-2 rounded-xl bg-primary px-5 py-2.5 text-xs font-semibold text-primary-foreground shadow-sm hover:opacity-90 disabled:opacity-50 cursor-pointer"
          >
            <Zap size={14} className="fill-current" />
            <span>
              {isSubmitting
                ? isDe
                  ? "Wird erstellt…"
                  : "Creating Cluster…"
                : isDe
                  ? "Benchmark-Cluster erstellen"
                  : "Create Benchmark Cluster"}
            </span>
          </button>
        </footer>
      </form>
    </div>
  );
}
