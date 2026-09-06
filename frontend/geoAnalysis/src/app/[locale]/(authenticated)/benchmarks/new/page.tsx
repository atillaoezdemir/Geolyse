"use client";

import { FormEvent, useEffect, useMemo, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowLeft,
  Award,
  Building2,
  ChevronDown,
  ChevronUp,
  Globe,
  Layers,
  Plus,
  Scale,
  Sliders,
  Sparkles,
  X,
  Zap,
} from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";

import {
  createBenchmarkCluster,
  deleteBenchmarkPreset,
  listBenchmarkPresets,
  saveBenchmarkPreset,
} from "@/api/benchmarks";
import { createProject, listProjects } from "@/api/projects";
import { ResourceState } from "@/components/project/resource-state";
import { AppSelect } from "@/components/ui/app-select";
import { useResource } from "@/hooks/use-resource";
import { cn } from "@/lib/utils";

export default function NewBenchmarkPage() {
  const { locale } = useParams<{ locale: string }>();
  const router = useRouter();
  const isDe = locale === "de";
  const presetT = useTranslations("benchmark_presets");
  const copilotT = useTranslations("copilot");

  const presetsResource = useResource(listBenchmarkPresets, true);
  const projectsResource = useResource(listProjects, true);

  const [mode, setMode] = useState<"preset" | "custom">("preset");
  const [selectedPresetKey, setSelectedPresetKey] = useState<string>("bavaria_cs");
  const [discipline, setDiscipline] = useState("informatik");
  const [saveAsPreset, setSaveAsPreset] = useState(false);

  // Custom mode state
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [primaryProjectId, setPrimaryProjectId] = useState<string>("");
  const [competitorProjectIds, setCompetitorProjectIds] = useState<string[]>([]);
  
  // Custom scope limits override map: projectId -> { website_url, include_path_prefixes, exclude_path_prefixes, max_urls, max_depth, max_pdfs }
  const [customConfigs, setCustomConfigs] = useState<
    Record<
      string,
      {
        website_url?: string;
        include_path_prefixes?: string;
        exclude_path_prefixes?: string;
        max_urls?: number;
        max_depth?: number;
        max_pdfs?: number;
      }
    >
  >({});
  // Scope & Limits popup modal state in Custom Mode
  const [editingScopeProject, setEditingScopeProject] = useState<{
    id: string;
    name: string;
    domain: string;
    website_url: string;
    include_path_prefixes: string;
    exclude_path_prefixes: string;
    max_urls: number;
    max_depth: number;
    max_pdfs: number;
  } | null>(null);
  const [showAdvancedInScopeModal, setShowAdvancedInScopeModal] = useState(false);

  // Inline competitor creation state
  const [showAddCompetitorModal, setShowAddCompetitorModal] = useState(false);
  const [newUniName, setNewUniName] = useState("");
  const [newUniUrl, setNewUniUrl] = useState("");
  const [newUniIncludePrefixes, setNewUniIncludePrefixes] = useState("/");
  const [newUniMaxUrls, setNewUniMaxUrls] = useState(25);
  const [newUniMaxPdfs, setNewUniMaxPdfs] = useState(5);
  const [showAdvancedInModal, setShowAdvancedInModal] = useState(false);
  const [newUniExcludePrefixes, setNewUniExcludePrefixes] = useState("");
  const [newUniMaxDepth, setNewUniMaxDepth] = useState(3);
  const [newUniSitemapUrl, setNewUniSitemapUrl] = useState("");
  const [isCreatingUni, setIsCreatingUni] = useState(false);

  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [copilotDraft, setCopilotDraft] = useState(false);

  const allProjects = useMemo(() => projectsResource.data || [], [projectsResource.data]);
  const presets = useMemo(() => (presetsResource.data || []).filter((preset) => preset.discipline === discipline), [presetsResource.data, discipline]);
  const activePreset = useMemo(() => presets.find((p) => p.preset_key === selectedPresetKey) || presets[0], [presets, selectedPresetKey]);

  const effectivePrimaryProjectId = primaryProjectId || (allProjects[0]?.id ?? "");

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const primaryId = params.get("primary_project_id");
    if (params.get("copilot") !== "1" || params.get("mode") !== "custom" || !primaryId) return;
    if (!allProjects.some((project) => project.id === primaryId)) return;
    setMode("custom");
    setPrimaryProjectId(primaryId);
    setCopilotDraft(true);
  }, [allProjects]);

  const toggleCompetitor = (projId: string) => {
    setCompetitorProjectIds((prev) =>
      prev.includes(projId) ? prev.filter((id) => id !== projId) : [...prev, projId],
    );
  };

  const handleOpenEditScope = (p: { id: string; name: string; domain: string; website_url: string; include_path_prefixes?: string[]; exclude_path_prefixes?: string[]; max_urls?: number; max_depth?: number; max_pdfs?: number }) => {
    const cfg = customConfigs[p.id];
    setEditingScopeProject({
      id: p.id,
      name: p.name,
      domain: p.domain,
      website_url: cfg?.website_url || p.website_url,
      include_path_prefixes: cfg?.include_path_prefixes || p.include_path_prefixes?.join(", ") || "/",
      exclude_path_prefixes: cfg?.exclude_path_prefixes || p.exclude_path_prefixes?.join(", ") || "",
      max_urls: cfg?.max_urls || p.max_urls || 25,
      max_depth: cfg?.max_depth || p.max_depth || 3,
      max_pdfs: cfg?.max_pdfs ?? (p.max_pdfs ?? 5),
    });
    setShowAdvancedInScopeModal(false);
  };

  const handleCustomizePreset = (presetKey: string) => {
    const preset = presets.find((p) => p.preset_key === presetKey);
    if (!preset) return;

    setName(preset.title);
    setDescription(preset.description);
    setMode("custom");
  };

  const handleDeleteWorkspacePreset = async (presetId?: string | null) => {
    if (!presetId) return;
    try {
      await deleteBenchmarkPreset(presetId);
      if (selectedPresetKey.startsWith("workspace:")) setSelectedPresetKey("");
      await presetsResource.reload();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to delete workspace preset");
    }
  };

  const handleCreateInlineUniversity = async (e: FormEvent) => {
    e.preventDefault();
    if (!newUniName || !newUniUrl) return;

    setIsCreatingUni(true);
    try {
      const includePrefixes = newUniIncludePrefixes.split(",").map((s) => s.trim()).filter(Boolean);
      const excludePrefixes = newUniExcludePrefixes.split(",").map((s) => s.trim()).filter(Boolean);

      const proj = await createProject({
        name: newUniName.trim(),
        website_url: newUniUrl.trim(),
        sitemap_url: newUniSitemapUrl.trim() || undefined,
        include_path_prefixes: includePrefixes.length ? includePrefixes : ["/"],
        exclude_path_prefixes: excludePrefixes.length ? excludePrefixes : undefined,
        max_urls: newUniMaxUrls,
        max_depth: newUniMaxDepth,
        max_pdfs: newUniMaxPdfs,
        max_pdfs_per_page: 3,
      });
      await projectsResource.reload();
      setCompetitorProjectIds((prev) => [...prev, proj.id]);
      setCustomConfigs((prev) => ({
        ...prev,
        [proj.id]: {
          website_url: newUniUrl.trim(),
          include_path_prefixes: newUniIncludePrefixes,
          exclude_path_prefixes: newUniExcludePrefixes,
          max_urls: newUniMaxUrls,
          max_depth: newUniMaxDepth,
          max_pdfs: newUniMaxPdfs,
        },
      }));
      setNewUniName("");
      setNewUniUrl("");
      setNewUniIncludePrefixes("/");
      setNewUniExcludePrefixes("");
      setNewUniMaxDepth(3);
      setNewUniSitemapUrl("");
      setShowAdvancedInModal(false);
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
          saved_preset_id: preset.source === "workspace" ? preset.id || undefined : undefined,
          discipline,
        });
        router.push(`/${locale}/benchmarks/${cluster.id}`);
      } else {
        if (!name.trim()) throw new Error(isDe ? "Bitte geben Sie einen Namen ein." : "Please enter a cluster name.");
        if (!effectivePrimaryProjectId) throw new Error(isDe ? "Bitte wählen Sie das Hauptprojekt aus." : "Please select a primary project.");
        if (!competitorProjectIds.length) throw new Error(isDe ? "Bitte wählen Sie mindestens 1 Mitbewerber aus." : "Please select at least 1 competitor university.");

        const projectConfigs = [
          {
            project_id: effectivePrimaryProjectId,
            role: "primary" as const,
            sort_order: 0,
            website_url: customConfigs[effectivePrimaryProjectId]?.website_url,
            include_path_prefixes: customConfigs[effectivePrimaryProjectId]?.include_path_prefixes?.split(",").map((s) => s.trim()).filter(Boolean),
            exclude_path_prefixes: customConfigs[effectivePrimaryProjectId]?.exclude_path_prefixes?.split(",").map((s) => s.trim()).filter(Boolean),
            max_urls: customConfigs[effectivePrimaryProjectId]?.max_urls,
            max_depth: customConfigs[effectivePrimaryProjectId]?.max_depth,
            max_pdfs: customConfigs[effectivePrimaryProjectId]?.max_pdfs,
          },
          ...competitorProjectIds.map((id, idx) => ({
            project_id: id,
            role: "competitor" as const,
            sort_order: idx + 1,
            website_url: customConfigs[id]?.website_url,
            include_path_prefixes: customConfigs[id]?.include_path_prefixes?.split(",").map((s) => s.trim()).filter(Boolean),
            exclude_path_prefixes: customConfigs[id]?.exclude_path_prefixes?.split(",").map((s) => s.trim()).filter(Boolean),
            max_urls: customConfigs[id]?.max_urls,
            max_depth: customConfigs[id]?.max_depth,
            max_pdfs: customConfigs[id]?.max_pdfs,
          })),
        ];

        const cluster = await createBenchmarkCluster({
          name: name.trim(),
          description: description.trim() || undefined,
          projects: projectConfigs,
          discipline,
        });
        if (saveAsPreset) {
          await saveBenchmarkPreset({ name: name.trim(), description: description.trim() || undefined, discipline, projects: projectConfigs });
        }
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
    <div className="w-full space-y-7 pb-12">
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
            ? "Vergleichen Sie Ihre Hochschule direkt mit regionalen oder thematischen Mitbewerbern auf Fakultätsebene."
            : "Set up a multi-university benchmark study to compare GEO scorecards, criteria, and core program pages."}
        </p>
      </header>

      {copilotDraft && (
        <p className="rounded-2xl border border-primary/25 bg-primary/5 px-4 py-3 text-sm text-primary">
          {copilotT("benchmark_draft_notice")}
        </p>
      )}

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
        <section className="rounded-3xl border bg-card p-5 shadow-sm">
          <label className="grid gap-2 text-xs font-semibold text-foreground sm:max-w-sm">
            <span>{presetT("discipline")}</span>
            <AppSelect value={discipline} onValueChange={(value) => { setDiscipline(value); setSelectedPresetKey(""); }} options={[{ value: "informatik", label: "Informatik" }, { value: "wirtschaftsinformatik", label: "Wirtschaftsinformatik" }, { value: "ecommerce", label: "E-Commerce" }, { value: "it_sicherheit", label: "IT-Sicherheit" }]} />
          </label>
        </section>
        {/* Preset Mode Form */}
        {mode === "preset" && (
          <div className="space-y-6">
            <section className="rounded-3xl border bg-card p-6 shadow-sm space-y-4">
              <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
                <Award size={16} className="text-primary" />
                <span>{isDe ? "Wählen Sie eine Benchmark-Vorlage:" : "Select a Benchmark Preset:"}</span>
              </h2>

              <div className="grid gap-3.5 sm:grid-cols-2">
                {presets.map((preset) => {
                  const isSelected = selectedPresetKey === preset.preset_key;
                  return (
                    <label
                      key={preset.preset_key}
                      onClick={() => setSelectedPresetKey(preset.preset_key)}
                      className="cursor-pointer block"
                    >
                      <div
                        className={cn(
                          "flex items-start gap-4 rounded-2xl border p-5 transition",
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
                          <p className="text-[10px] font-semibold text-primary">{preset.suggested_projects.length} {presetT("members")} · {preset.source === "workspace" ? presetT("workspace") : presetT("system")}</p>

                          {preset.source === "workspace" && (
                            <button type="button" onClick={(event) => { event.preventDefault(); event.stopPropagation(); void handleDeleteWorkspacePreset(preset.id); }} className="text-[10px] font-semibold text-destructive hover:underline">
                              {isDe ? "Vorlage löschen" : "Delete preset"}
                            </button>
                          )}

                          <div className="flex flex-wrap gap-1.5 pt-2">
                            {preset.suggested_projects.map((u) => (
                              <span
                                key={u.domain + u.name}
                                className={cn(
                                  "rounded-md border px-2 py-0.5 text-[10px] font-medium flex items-center gap-1",
                                  u.role === "primary"
                                    ? "border-primary/40 bg-primary/10 text-primary font-bold"
                                    : "border-border bg-background text-muted-foreground",
                                )}
                              >
                                {u.role === "primary" ? "⭐ " : ""}
                                <span>{u.name}</span>
                                {u.faculty_name && (
                                  <span className="rounded bg-muted px-1 text-[9px] text-foreground font-mono">
                                    {u.faculty_name}
                                  </span>
                                )}
                              </span>
                            ))}
                          </div>
                        </div>
                      </div>
                    </label>
                  );
                })}
              </div>
              {!presets.length && <p className="text-sm text-muted-foreground">{presetT("empty")}</p>}
            </section>

            {/* Detailed Scopes & Limits Preview for Selected Preset */}
            {activePreset && (
              <section className="rounded-3xl border bg-card p-6 shadow-sm space-y-4">
                <div className="flex items-center justify-between">
                  <div className="space-y-0.5">
                    <h3 className="text-sm font-bold text-foreground flex items-center gap-2">
                      <Sliders size={16} className="text-primary" />
                      <span>{isDe ? "Fakultäts-Kapselung & Crawl-Limits dieser Vorlage" : "Faculty Scopes & Limits in this Preset"}</span>
                    </h3>
                    <p className="text-xs text-muted-foreground">
                      {isDe
                        ? "Jede Hochschule wird auf ihre spezifische Informatik-Fakultät mit maximal 25 Seiten und 5 PDFs limitiert."
                        : "Each university is precisely scoped to its faculty sub-path with a balanced 25 URLs & 5 PDFs limit."}
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => handleCustomizePreset(activePreset.preset_key)}
                    className="inline-flex items-center gap-1.5 rounded-xl border bg-background px-3 py-1.5 text-xs font-semibold text-foreground hover:bg-muted transition cursor-pointer shadow-xs"
                  >
                    <span>{isDe ? "✏️ Vorlage anpassen" : "✏️ Customize Preset"}</span>
                  </button>
                </div>

                <div className="grid gap-3 sm:grid-cols-2">
                  {activePreset.suggested_projects.map((u) => (
                    <div
                      key={u.domain + u.name}
                      className={cn(
                        "rounded-2xl border p-3.5 space-y-2 text-xs",
                        u.role === "primary" ? "border-primary/30 bg-primary/[0.02]" : "border-border bg-muted/10",
                      )}
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-foreground truncate">{u.name}</span>
                        <span className="rounded bg-muted px-1.5 py-0.5 text-[10px] font-mono text-muted-foreground">
                          {u.domain}
                        </span>
                      </div>
                      <div className="space-y-1 text-[11px] text-muted-foreground font-mono truncate">
                        <div className="flex items-center gap-1">
                          <Globe size={11} className="shrink-0 text-primary" />
                          <span className="truncate">{u.website_url}</span>
                        </div>
                        <div className="flex items-center gap-1">
                          <Layers size={11} className="shrink-0 text-amber-500" />
                          <span>Prefix: {u.include_path_prefixes?.join(", ") || "/"}</span>
                        </div>
                      </div>
                      <div className="flex items-center justify-between pt-1 border-t text-[10px] font-semibold text-foreground">
                        <span>Max URLs: {u.max_urls || 25}</span>
                        <span>Max PDFs: {u.max_pdfs || 5}</span>
                      </div>
                    </div>
                  ))}
                </div>
              </section>
            )}
          </div>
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
              <label className="flex items-center gap-2 text-xs font-medium text-muted-foreground">
                <input type="checkbox" checked={saveAsPreset} onChange={(event) => setSaveAsPreset(event.target.checked)} className="size-4 accent-primary" />
                {presetT("save_shared")}
              </label>
            </section>

            {/* Primary Project Picker with Scope Config */}
            <section className="rounded-3xl border bg-card p-6 shadow-sm space-y-4">
              <h2 className="text-base font-semibold text-foreground flex items-center gap-2">
                <Building2 size={16} className="text-primary" />
                <span>{isDe ? "2. Hauptprojekt (Ihre Hochschule) *" : "2. Primary Project (Your Institution) *"}</span>
              </h2>
              <p className="text-xs text-muted-foreground">
                {isDe
                  ? "Wählen Sie das primäre Projekt und passen Sie bei Bedarf die Fakultäts-URL oder Limits an."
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

            {/* Competitor Projects Picker & Inline Configuration */}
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
                  onClick={() => setShowAddCompetitorModal(true)}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-dashed border-primary/40 bg-primary/5 px-3 py-1.5 text-xs font-semibold text-primary hover:bg-primary/10 transition cursor-pointer"
                >
                  <Plus size={14} />
                  <span>{isDe ? "Neue Hochschule anlegen" : "Add New University"}</span>
                </button>
              </div>

              <div className="grid gap-3.5 sm:grid-cols-2 xl:grid-cols-3">
                {allProjects
                  .filter((p) => p.id !== effectivePrimaryProjectId)
                  .map((p) => {
                    const isChecked = competitorProjectIds.includes(p.id);

                    return (
                      <div
                        key={p.id}
                        className={cn(
                          "rounded-2xl border p-4 transition flex items-center justify-between gap-3",
                          isChecked
                            ? "border-primary bg-primary/5 ring-1 ring-primary/60"
                            : "border-border bg-card",
                        )}
                      >
                        <label
                          onClick={() => toggleCompetitor(p.id)}
                          className="flex items-start gap-3 min-w-0 flex-1 cursor-pointer"
                        >
                          <input
                            type="checkbox"
                            checked={isChecked}
                            onChange={() => toggleCompetitor(p.id)}
                            className="mt-0.5 size-4 accent-primary"
                          />
                          <div className="min-w-0 flex-1">
                            <p className="text-xs font-semibold text-foreground truncate">{p.name}</p>
                            <p className="text-[11px] text-muted-foreground font-mono truncate">{p.domain}</p>
                          </div>
                        </label>

                        {isChecked && (
                          <button
                            type="button"
                            onClick={(e) => {
                              e.stopPropagation();
                              handleOpenEditScope(p);
                            }}
                            className="inline-flex items-center gap-1.5 rounded-lg border bg-background px-2.5 py-1 text-xs font-semibold text-muted-foreground hover:text-foreground hover:border-primary/50 transition cursor-pointer shadow-2xs shrink-0"
                            title={isDe ? "Scope & Limits anpassen" : "Configure Scope & Limits"}
                          >
                            <Sliders size={12} className="text-primary" />
                            <span>{isDe ? "Scopes" : "Scopes"}</span>
                          </button>
                        )}
                      </div>
                    );
                  })}
              </div>
            </section>
          </div>
        )}

        {error && (
          <div className="rounded-2xl border border-destructive/40 bg-destructive/10 p-4 text-xs font-semibold text-destructive">
            {error}
          </div>
        )}

        {/* Submit Bar */}
        <div className="flex items-center justify-end gap-3 pt-4 border-t">
          <Link
            href={`/${locale}/benchmarks`}
            className="rounded-xl border bg-background px-4 py-2.5 text-xs font-semibold text-muted-foreground hover:bg-muted transition"
          >
            {isDe ? "Abbrechen" : "Cancel"}
          </Link>

          <button
            type="submit"
            disabled={isSubmitting}
            className="inline-flex items-center gap-2 rounded-xl bg-primary px-6 py-2.5 text-xs font-semibold text-primary-foreground shadow-sm transition hover:opacity-90 disabled:opacity-50 cursor-pointer"
          >
            <Zap size={14} className="fill-current" />
            <span>
              {isSubmitting
                ? isDe
                  ? "Wird erstellt…"
                  : "Creating…"
                : isDe
                  ? "Benchmark-Cluster erstellen"
                  : "Create Benchmark Cluster"}
            </span>
          </button>
        </div>
      </form>

      {/* Modal: Inline Competitor Project Creation */}
      {showAddCompetitorModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 backdrop-blur-xs p-4 animate-in fade-in-0">
          <div className="w-full max-w-md rounded-3xl border bg-card p-6 shadow-2xl space-y-4">
            <h3 className="text-base font-bold text-foreground">
              {isDe ? "Neue Mitbewerber-Hochschule anlegen" : "Add Competitor University Project"}
            </h3>
            <p className="text-xs text-muted-foreground">
              {isDe
                ? "Geben Sie den Namen und die Fakültats-URL ein, um sie direkt dem Benchmark hinzuzufügen."
                : "Provide the name and faculty website URL to add it directly to this benchmark."}
            </p>

            <form onSubmit={handleCreateInlineUniversity} className="space-y-3.5">
              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Hochschul- & Fakultätsname *" : "University & Faculty Name *"}</span>
                <input
                  required
                  placeholder={isDe ? "z.B. OTH Regensburg - Fakultät IM" : "e.g. OTH Regensburg - CS"}
                  value={newUniName}
                  onChange={(e) => setNewUniName(e.target.value)}
                  className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                />
              </label>

              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Fakultäts-Website / Seed-URL *" : "Faculty Website / Seed URL *"}</span>
                <input
                  required
                  type="url"
                  placeholder="https://www.oth-regensburg.de/fakultaeten/informatik-und-mathematik"
                  value={newUniUrl}
                  onChange={(e) => setNewUniUrl(e.target.value)}
                  className="rounded-xl border bg-background px-3 py-2 text-xs font-mono focus:border-primary focus:outline-none"
                />
              </label>

              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Eingeschränkte Pfade (Path Prefixes):" : "Included path prefixes:"}</span>
                <input
                  placeholder="/fakultaeten/informatik-und-mathematik/"
                  value={newUniIncludePrefixes}
                  onChange={(e) => setNewUniIncludePrefixes(e.target.value)}
                  className="rounded-xl border bg-background px-3 py-2 text-xs font-mono focus:border-primary focus:outline-none"
                />
              </label>

              <div className="grid grid-cols-2 gap-3">
                <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                  <span>Max URLs:</span>
                  <input
                    type="number"
                    min={5}
                    max={150}
                    value={newUniMaxUrls}
                    onChange={(e) => setNewUniMaxUrls(parseInt(e.target.value, 10) || 25)}
                    className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                  />
                </label>

                <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                  <span>Max PDFs:</span>
                  <input
                    type="number"
                    min={0}
                    max={20}
                    value={newUniMaxPdfs}
                    onChange={(e) => setNewUniMaxPdfs(parseInt(e.target.value, 10) || 0)}
                    className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                  />
                </label>
              </div>

              {/* Option B: Advanced Crawl Settings Accordion */}
              <div className="pt-1">
                <button
                  type="button"
                  onClick={() => setShowAdvancedInModal(!showAdvancedInModal)}
                  className="inline-flex items-center gap-1.5 text-xs font-semibold text-primary hover:underline cursor-pointer select-none"
                >
                  <Sliders size={13} />
                  <span>{isDe ? "Erweiterte Crawl-Einstellungen" : "Advanced Crawl Settings"}</span>
                  {showAdvancedInModal ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                </button>

                {showAdvancedInModal && (
                  <div className="mt-3 space-y-3 rounded-2xl border bg-muted/40 p-3.5 text-xs animate-in fade-in-0 duration-200">
                    <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                      <span>{isDe ? "Auszuschließende Pfad-Präfixe:" : "Exclude path prefixes:"}</span>
                      <input
                        placeholder="/presse/, /news/, /archiv/, /impressum/"
                        value={newUniExcludePrefixes}
                        onChange={(e) => setNewUniExcludePrefixes(e.target.value)}
                        className="rounded-xl border bg-background px-3 py-2 text-xs font-mono focus:border-primary focus:outline-none"
                      />
                    </label>

                    <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                      <span>{isDe ? "Maximale Crawl-Tiefe (Max Depth):" : "Max depth:"}</span>
                      <input
                        type="number"
                        min={1}
                        max={6}
                        value={newUniMaxDepth}
                        onChange={(e) => setNewUniMaxDepth(parseInt(e.target.value, 10) || 3)}
                        className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                      />
                    </label>

                    <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                      <span>{isDe ? "Benutzerdefinierte Sitemap-URL (optional):" : "Custom Sitemap URL (Optional):"}</span>
                      <input
                        type="url"
                        placeholder="https://www.oth-regensburg.de/sitemap.xml"
                        value={newUniSitemapUrl}
                        onChange={(e) => setNewUniSitemapUrl(e.target.value)}
                        className="rounded-xl border bg-background px-3 py-2 text-xs font-mono focus:border-primary focus:outline-none"
                      />
                    </label>
                  </div>
                )}
              </div>

              <div className="flex items-center justify-end gap-2 pt-2 border-t">
                <button
                  type="button"
                  onClick={() => setShowAddCompetitorModal(false)}
                  className="rounded-xl border px-3 py-2 text-xs font-semibold text-muted-foreground hover:bg-muted transition cursor-pointer"
                >
                  {isDe ? "Abbrechen" : "Cancel"}
                </button>
                <button
                  type="submit"
                  disabled={isCreatingUni}
                  className="rounded-xl bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground hover:opacity-90 transition disabled:opacity-50 cursor-pointer"
                >
                  {isCreatingUni ? (isDe ? "Wird angelegt…" : "Creating…") : isDe ? "Anlegen & Hinzufügen" : "Create & Add"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal: Edit Scope & Limits for Custom Mode Project */}
      {editingScopeProject && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 backdrop-blur-xs p-4 animate-in fade-in-0">
          <div className="w-full max-w-md rounded-3xl border bg-card p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between border-b pb-3">
              <div>
                <h3 className="text-base font-bold text-foreground">
                  {isDe ? "Fakultäts-Scope & Limits anpassen" : "Configure Scope & Crawl Limits"}
                </h3>
                <p className="text-xs text-muted-foreground truncate max-w-xs">
                  {editingScopeProject.name} ({editingScopeProject.domain})
                </p>
              </div>
              <button
                type="button"
                onClick={() => setEditingScopeProject(null)}
                className="rounded-lg p-1.5 text-muted-foreground hover:bg-muted transition cursor-pointer"
              >
                <X size={16} />
              </button>
            </div>

            <form
              onSubmit={(e) => {
                e.preventDefault();
                setCustomConfigs((prev) => ({
                  ...prev,
                  [editingScopeProject.id]: {
                    website_url: editingScopeProject.website_url,
                    include_path_prefixes: editingScopeProject.include_path_prefixes,
                    exclude_path_prefixes: editingScopeProject.exclude_path_prefixes,
                    max_urls: editingScopeProject.max_urls,
                    max_depth: editingScopeProject.max_depth,
                    max_pdfs: editingScopeProject.max_pdfs,
                  },
                }));
                setEditingScopeProject(null);
              }}
              className="space-y-3.5"
            >
              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Fakultäts-Website / Seed-URL:" : "Faculty Website / Seed URL:"}</span>
                <input
                  required
                  type="url"
                  value={editingScopeProject.website_url}
                  onChange={(e) =>
                    setEditingScopeProject((prev) => prev && { ...prev, website_url: e.target.value })
                  }
                  className="rounded-xl border bg-background px-3 py-2 text-xs font-mono focus:border-primary focus:outline-none"
                />
              </label>

              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Eingeschränkte Pfade (Path Prefixes):" : "Included path prefixes:"}</span>
                <input
                  value={editingScopeProject.include_path_prefixes}
                  placeholder="/in/, /fakultaeten/in/"
                  onChange={(e) =>
                    setEditingScopeProject((prev) => prev && { ...prev, include_path_prefixes: e.target.value })
                  }
                  className="rounded-xl border bg-background px-3 py-2 text-xs font-mono focus:border-primary focus:outline-none"
                />
              </label>

              <div className="grid grid-cols-2 gap-3">
                <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                  <span>Max URLs:</span>
                  <input
                    type="number"
                    min={5}
                    max={150}
                    value={editingScopeProject.max_urls}
                    onChange={(e) =>
                      setEditingScopeProject(
                        (prev) => prev && { ...prev, max_urls: parseInt(e.target.value, 10) || 25 },
                      )
                    }
                    className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                  />
                </label>

                <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                  <span>Max PDFs:</span>
                  <input
                    type="number"
                    min={0}
                    max={20}
                    value={editingScopeProject.max_pdfs}
                    onChange={(e) =>
                      setEditingScopeProject(
                        (prev) => prev && { ...prev, max_pdfs: parseInt(e.target.value, 10) || 0 },
                      )
                    }
                    className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                  />
                </label>
              </div>

              {/* Option B: Advanced Crawl Settings Accordion (without keywords) */}
              <div className="pt-1">
                <button
                  type="button"
                  onClick={() => setShowAdvancedInScopeModal(!showAdvancedInScopeModal)}
                  className="inline-flex items-center gap-1.5 text-xs font-semibold text-primary hover:underline cursor-pointer select-none"
                >
                  <Sliders size={13} />
                  <span>{isDe ? "Erweiterte Crawl-Einstellungen" : "Advanced Crawl Settings"}</span>
                  {showAdvancedInScopeModal ? <ChevronUp size={13} /> : <ChevronDown size={13} />}
                </button>

                {showAdvancedInScopeModal && (
                  <div className="mt-2.5 space-y-3 rounded-2xl border bg-muted/40 p-3.5 text-xs animate-in fade-in-0 duration-200">
                    <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                      <span>{isDe ? "Auszuschließende Pfad-Präfixe:" : "Exclude path prefixes:"}</span>
                      <input
                        placeholder="/presse/, /news/, /archiv/, /impressum/"
                        value={editingScopeProject.exclude_path_prefixes}
                        onChange={(e) =>
                          setEditingScopeProject((prev) => prev && { ...prev, exclude_path_prefixes: e.target.value })
                        }
                        className="rounded-xl border bg-background px-3 py-2 text-xs font-mono focus:border-primary focus:outline-none"
                      />
                    </label>

                    <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                      <span>{isDe ? "Maximale Crawl-Tiefe (Max Depth):" : "Max depth:"}</span>
                      <input
                        type="number"
                        min={1}
                        max={6}
                        value={editingScopeProject.max_depth}
                        onChange={(e) =>
                          setEditingScopeProject(
                            (prev) => prev && { ...prev, max_depth: parseInt(e.target.value, 10) || 3 },
                          )
                        }
                        className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                      />
                    </label>
                  </div>
                )}
              </div>

              <div className="flex items-center justify-end gap-2 pt-3 border-t">
                <button
                  type="button"
                  onClick={() => setEditingScopeProject(null)}
                  className="rounded-xl border px-3 py-2 text-xs font-semibold text-muted-foreground hover:bg-muted transition cursor-pointer"
                >
                  {isDe ? "Abbrechen" : "Cancel"}
                </button>
                <button
                  type="submit"
                  className="rounded-xl bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground hover:opacity-90 transition cursor-pointer shadow-xs"
                >
                  {isDe ? "Speichern" : "Save Changes"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
