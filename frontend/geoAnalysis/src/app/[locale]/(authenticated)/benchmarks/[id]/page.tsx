"use client";

import { FormEvent, useCallback, useEffect, useMemo, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import {
  ArrowLeft,
  Award,
  Check,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Download,
  LoaderCircle,
  Play,
  Sliders,
  SlidersHorizontal,
  X,
} from "lucide-react";
import Link from "next/link";

import {
  getBenchmarkAnalytics,
  getBenchmarkCluster,
  getBenchmarkCurriculumMatrix,
  triggerClusterAnalysis,
  updateBenchmarkCurriculumSignal,
  updateBenchmarkMemberConfig,
} from "@/api/benchmarks";
import { triggerProjectAnalysis } from "@/api/pipelines";
import { activeRunFromError } from "@/lib/pipeline-runs";
import type {
  BenchmarkLeaderboardItem,
  CurriculumMatrixResponse,
  CurriculumProgramComparison,
  CurriculumSignal,
  CurriculumSignalUpdateInput,
} from "@/api/types";
import { ResourceState } from "@/components/project/resource-state";
import { CustomizableDashboard } from "@/components/dashboard-custom";
import { useResource } from "@/hooks/use-resource";
import { cn } from "@/lib/utils";

const PALETTE = [
  { stroke: "#10b981", fill: "rgba(16, 185, 129, 0.18)", name: "emerald", border: "border-emerald-500", text: "text-emerald-600 dark:text-emerald-400", bg: "bg-emerald-500/10" },
  { stroke: "#3b82f6", fill: "rgba(59, 130, 246, 0.18)", name: "blue", border: "border-blue-500", text: "text-blue-600 dark:text-blue-400", bg: "bg-blue-500/10" },
  { stroke: "#f59e0b", fill: "rgba(245, 158, 11, 0.18)", name: "amber", border: "border-amber-500", text: "text-amber-600 dark:text-amber-400", bg: "bg-amber-500/10" },
  { stroke: "#8b5cf6", fill: "rgba(139, 92, 246, 0.18)", name: "purple", border: "border-purple-500", text: "text-purple-600 dark:text-purple-400", bg: "bg-purple-500/10" },
];

interface EditingScopeConfig {
  project_id: string;
  name: string;
  domain: string;
  website_url: string;
  include_path_prefixes: string;
  exclude_path_prefixes?: string;
  max_urls: number;
  max_depth?: number;
  max_pdfs: number;
}

interface EditingSignalState {
  project_id: string;
  project_name: string;
  discipline: string;
  signal: CurriculumSignal;
}

export default function BenchmarkClusterDetailPage() {
  const { id, locale } = useParams<{ id: string; locale: string }>();
  const router = useRouter();
  const isDe = locale === "de";

  const fetchAnalytics = useCallback(() => getBenchmarkAnalytics(id), [id]);
  const resource = useResource(fetchAnalytics, Boolean(id));
  const clusterResource = useResource(useCallback(() => getBenchmarkCluster(id), [id]), Boolean(id));

  // Discipline state for Curriculum Matrix
  const [activeDiscipline, setActiveDiscipline] = useState<string>("informatik");
  const [curriculumData, setCurriculumData] = useState<CurriculumMatrixResponse | null>(null);
  const [loadingCurriculum, setLoadingCurriculum] = useState(false);

  const [isTriggeringAll, setIsTriggeringAll] = useState(false);
  const [startingProjectId, setStartingProjectId] = useState<string | null>(null);
  const [triggerNotice, setTriggerNotice] = useState<string | null>(null);

  // Edit scope & limits modal state
  const [editingConfig, setEditingConfig] = useState<EditingScopeConfig | null>(null);
  const [showAdvancedInScopeModal, setShowAdvancedInScopeModal] = useState(false);
  const [isSavingConfig, setIsSavingConfig] = useState(false);

  // Edit curriculum signal modal state
  const [editingSignal, setEditingSignal] = useState<EditingSignalState | null>(null);
  const [isSavingSignal, setIsSavingSignal] = useState(false);

  // Dashboard layout customization edit mode
  const [isEditMode, setIsEditMode] = useState(false);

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

  // Load curriculum matrix whenever discipline or cluster id changes
  const loadCurriculumMatrix = useCallback(async (disc: string) => {
    if (!id) return;
    setLoadingCurriculum(true);
    try {
      const res = await getBenchmarkCurriculumMatrix(id, disc);
      setCurriculumData(res);
    } catch (err) {
      console.error("Failed to load curriculum matrix", err);
    } finally {
      setLoadingCurriculum(false);
    }
  }, [id]);

  useEffect(() => {
    if (clusterResource.data?.discipline) setActiveDiscipline(clusterResource.data.discipline);
  }, [clusterResource.data?.discipline]);

  useEffect(() => {
    void loadCurriculumMatrix(activeDiscipline);
  }, [activeDiscipline, loadCurriculumMatrix]);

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

  const handleOpenEditScope = (item: BenchmarkLeaderboardItem) => {
    setEditingConfig({
      project_id: item.project_id,
      name: item.name,
      domain: item.domain,
      website_url: item.website_url,
      include_path_prefixes: "/",
      exclude_path_prefixes: "",
      max_urls: 25,
      max_depth: 3,
      max_pdfs: 5,
    });
    setShowAdvancedInScopeModal(false);
  };

  const handleSaveScopeConfig = async (e: FormEvent) => {
    e.preventDefault();
    if (!editingConfig) return;

    setIsSavingConfig(true);
    try {
      const includePrefixes = editingConfig.include_path_prefixes
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);
      const excludePrefixes = editingConfig.exclude_path_prefixes
        ?.split(",")
        .map((s) => s.trim())
        .filter(Boolean);

      await updateBenchmarkMemberConfig(id, editingConfig.project_id, {
        website_url: editingConfig.website_url.trim(),
        include_path_prefixes: includePrefixes.length ? includePrefixes : ["/"],
        exclude_path_prefixes: excludePrefixes?.length ? excludePrefixes : undefined,
        max_urls: editingConfig.max_urls,
        max_depth: editingConfig.max_depth ?? 3,
        max_pdfs: editingConfig.max_pdfs,
      });

      setTriggerNotice(
        isDe
          ? `✅ Scopes und Limits für "${editingConfig.name}" erfolgreich aktualisiert!`
          : `✅ Scopes and limits updated for "${editingConfig.name}"!`,
      );
      setEditingConfig(null);
      await resource.reload();
      setTimeout(() => setTriggerNotice(null), 5000);
    } catch (err) {
      console.error("Failed to update member config", err);
    } finally {
      setIsSavingConfig(false);
    }
  };

  const handleOpenEditSignal = (item: CurriculumProgramComparison) => {
    setEditingSignal({
      project_id: item.project_id,
      project_name: item.name,
      discipline: activeDiscipline,
      signal: { ...item.signal },
    });
  };

  const handleSaveSignal = async (e: FormEvent) => {
    e.preventDefault();
    if (!editingSignal) return;

    setIsSavingSignal(true);
    try {
      const payload: CurriculumSignalUpdateInput = {
        degree: editingSignal.signal.degree,
        standard_semesters: editingSignal.signal.standard_semesters,
        ects: editingSignal.signal.ects,
        praxissemester_info: editingSignal.signal.praxissemester_info,
        has_mandatory_internship: editingSignal.signal.has_mandatory_internship,
        internship_weeks: editingSignal.signal.internship_weeks || undefined,
        vorpraxis_info: editingSignal.signal.vorpraxis_info,
        admission_status: editingSignal.signal.admission_status,
        is_nc_free: editingSignal.signal.is_nc_free,
        application_window: editingSignal.signal.application_window,
        study_model: editingSignal.signal.study_model,
        twin_or_international: editingSignal.signal.twin_or_international,
        semester_fee: editingSignal.signal.semester_fee,
        campus_location: editingSignal.signal.campus_location,
        accreditation: editingSignal.signal.accreditation,
        geo_positioning_summary: editingSignal.signal.geo_positioning_summary,
      };

      await updateBenchmarkCurriculumSignal(id, editingSignal.project_id, activeDiscipline, payload);
      setEditingSignal(null);
      await loadCurriculumMatrix(activeDiscipline);
      setTriggerNotice(
        isDe ? "✅ Studienstruktur-Daten erfolgreich aktualisiert!" : "✅ Curriculum signals successfully updated!",
      );
      setTimeout(() => setTriggerNotice(null), 4000);
    } catch (err) {
      console.error("Failed to save signal", err);
    } finally {
      setIsSavingSignal(false);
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
        ...analytics.leaderboard.map((l) => `"${crit.scores[l.project_id] ?? ""}"`),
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

  return (
    <div className="w-full max-w-full space-y-8 pb-16">
      {/* Header Banner */}
      <header className="rounded-3xl border bg-card p-6 shadow-sm space-y-4">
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

        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-5 border-b pb-4">
          <div>
            <h1 className="text-3xl font-bold tracking-tight text-foreground">{analytics.name}</h1>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <Link
              href={`/${locale}/benchmarks/${id}/settings`}
              className="inline-flex items-center gap-2 rounded-xl border bg-background px-4 py-2.5 text-xs font-semibold text-foreground hover:bg-muted shadow-sm transition"
            >
              <Sliders size={14} className="text-muted-foreground" />
              <span>{isDe ? "Einstellungen" : "Settings"}</span>
            </Link>

            <button
              type="button"
              onClick={() => setIsEditMode((prev) => !prev)}
              className={cn(
                "inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-semibold shadow-sm transition cursor-pointer",
                isEditMode
                  ? "bg-primary text-primary-foreground hover:opacity-90 ring-2 ring-primary/20"
                  : "border bg-background text-foreground hover:bg-muted",
              )}
            >
              {isEditMode ? (
                <>
                  <Check size={14} />
                  <span>{isDe ? "Fertigstellen" : "Done"}</span>
                </>
              ) : (
                <>
                  <SlidersHorizontal size={14} className="text-muted-foreground" />
                  <span>{isDe ? "Dashboard anpassen" : "Customize Dashboard"}</span>
                </>
              )}
            </button>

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
        <div className="flex flex-wrap items-center gap-2 pt-0">
          {leaderboard.map((item, idx) => {
            const color = PALETTE[idx % PALETTE.length];
            return (
              <div
                key={item.project_id}
                className={cn(
                  "inline-flex max-w-56 items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold",
                  color.border,
                  color.bg,
                )}
              >
                <span className="size-2.5 rounded-full" style={{ backgroundColor: color.stroke }} />
                <span className="truncate text-foreground">{item.name}</span>
                {item.role === "primary" && (
                  <span className="text-[10px] uppercase font-bold text-primary">({isDe ? "Haupt" : "Primary"})</span>
                )}
              </div>
            );
          })}
        </div>
      </header>

      {/* Fully Modular Benchmark Dashboard Grid */}
      <CustomizableDashboard
        scope="benchmark"
        scopeId={id}
        isEditMode={isEditMode}
        onToggleEditMode={setIsEditMode}
        hideToolbarWhenNotEditing={true}
        contextData={{
          clusterId: id,
          locale,
          analytics,
          curriculumData,
          loadingCurriculum,
          activeDiscipline,
          onSelectDiscipline: setActiveDiscipline,
          onTriggerAll: handleTriggerAll,
          isTriggeringAll,
          onTriggerSingle: handleTriggerSingle,
          startingProjectId,
          onOpenEditScope: handleOpenEditScope,
          onOpenEditSignal: handleOpenEditSignal,
        }}
      />

      {/* Modal: Edit Scope & Crawl Limits */}
      {editingConfig && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 backdrop-blur-xs p-4 animate-in fade-in-0">
          <div className="w-full max-w-md rounded-3xl border bg-card p-6 shadow-2xl space-y-4">
            <div className="flex items-center justify-between border-b pb-3">
              <div>
                <h3 className="text-base font-bold text-foreground">
                  {isDe ? "Fakultäts-Scope & Limits anpassen" : "Configure Scope & Crawl Limits"}
                </h3>
                <p className="text-xs text-muted-foreground">{editingConfig.name}</p>
              </div>
              <button
                type="button"
                onClick={() => setEditingConfig(null)}
                className="rounded-lg p-1.5 text-muted-foreground hover:bg-muted transition cursor-pointer"
              >
                <X size={16} />
              </button>
            </div>

            <form onSubmit={handleSaveScopeConfig} className="space-y-3.5">
              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Fakultäts-Website / Seed-URL:" : "Faculty Website / Seed URL:"}</span>
                <input
                  required
                  type="url"
                  value={editingConfig.website_url}
                  onChange={(e) =>
                    setEditingConfig((prev) => prev && { ...prev, website_url: e.target.value })
                  }
                  className="rounded-xl border bg-background px-3 py-2 text-xs font-mono focus:border-primary focus:outline-none"
                />
              </label>

              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Eingeschränkte Pfade (Path Prefixes):" : "Included path prefixes:"}</span>
                <input
                  value={editingConfig.include_path_prefixes}
                  placeholder="/in/, /fakultaeten/in/"
                  onChange={(e) =>
                    setEditingConfig((prev) => prev && { ...prev, include_path_prefixes: e.target.value })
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
                    value={editingConfig.max_urls}
                    onChange={(e) =>
                      setEditingConfig(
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
                    value={editingConfig.max_pdfs}
                    onChange={(e) =>
                      setEditingConfig(
                        (prev) => prev && { ...prev, max_pdfs: parseInt(e.target.value, 10) || 0 },
                      )
                    }
                    className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                  />
                </label>
              </div>

              {/* Advanced Crawl Settings Accordion (without keywords) */}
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
                        value={editingConfig.exclude_path_prefixes || ""}
                        onChange={(e) =>
                          setEditingConfig((prev) => prev && { ...prev, exclude_path_prefixes: e.target.value })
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
                        value={editingConfig.max_depth ?? 3}
                        onChange={(e) =>
                          setEditingConfig(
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
                  onClick={() => setEditingConfig(null)}
                  className="rounded-xl border px-3 py-2 text-xs font-semibold text-muted-foreground hover:bg-muted transition cursor-pointer"
                >
                  {isDe ? "Abbrechen" : "Cancel"}
                </button>
                <button
                  type="submit"
                  disabled={isSavingConfig}
                  className="rounded-xl bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground hover:opacity-90 transition disabled:opacity-50 cursor-pointer shadow-xs"
                >
                  {isSavingConfig ? (isDe ? "Wird gespeichert…" : "Saving…") : isDe ? "Speichern" : "Save Changes"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Modal: Edit Academic Signals & Curriculum Values */}
      {editingSignal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 backdrop-blur-xs p-4 animate-in fade-in-0">
          <div className="w-full max-w-lg rounded-3xl border bg-card p-6 shadow-2xl space-y-4 max-h-[90vh] overflow-y-auto">
            <div className="flex items-center justify-between border-b pb-3 sticky top-0 bg-card z-10">
              <div>
                <h3 className="text-base font-bold text-foreground">
                  {isDe ? "Studienstruktur & Signalwerte anpassen" : "Edit Curriculum & Academic Signals"}
                </h3>
                <p className="text-xs text-muted-foreground">
                  {editingSignal.project_name} · {editingSignal.discipline.toUpperCase()}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setEditingSignal(null)}
                className="rounded-lg p-1.5 text-muted-foreground hover:bg-muted transition cursor-pointer"
              >
                <X size={16} />
              </button>
            </div>

            <form onSubmit={handleSaveSignal} className="space-y-3.5">
              <div className="grid grid-cols-2 gap-3">
                <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                  <span>{isDe ? "Abschlussgrad:" : "Degree:"}</span>
                  <input
                    value={editingSignal.signal.degree}
                    onChange={(e) =>
                      setEditingSignal((prev) => prev && { ...prev, signal: { ...prev.signal, degree: e.target.value } })
                    }
                    className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                  />
                </label>

                <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                  <span>{isDe ? "Regelstudienzeit (Semester):" : "Standard Semesters:"}</span>
                  <input
                    type="number"
                    value={editingSignal.signal.standard_semesters}
                    onChange={(e) =>
                      setEditingSignal((prev) => prev && { ...prev, signal: { ...prev.signal, standard_semesters: parseInt(e.target.value, 10) || 7 } })
                    }
                    className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                  />
                </label>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                  <span>ECTS:</span>
                  <input
                    type="number"
                    value={editingSignal.signal.ects}
                    onChange={(e) =>
                      setEditingSignal((prev) => prev && { ...prev, signal: { ...prev.signal, ects: parseInt(e.target.value, 10) || 210 } })
                    }
                    className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                  />
                </label>

                <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                  <span>{isDe ? "Zulassungs-Status (NC):" : "Admission Status:"}</span>
                  <input
                    value={editingSignal.signal.admission_status}
                    onChange={(e) =>
                      setEditingSignal((prev) => prev && { ...prev, signal: { ...prev.signal, admission_status: e.target.value } })
                    }
                    className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                  />
                </label>
              </div>

              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Praxissemester-Details (Unternehmen):" : "Internship Details:"}</span>
                <input
                  value={editingSignal.signal.praxissemester_info}
                  onChange={(e) =>
                    setEditingSignal((prev) => prev && { ...prev, signal: { ...prev.signal, praxissemester_info: e.target.value } })
                  }
                  className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                />
              </label>

              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Vorpraxis / Vorpraktikum:" : "Pre-Study Internship:"}</span>
                <input
                  value={editingSignal.signal.vorpraxis_info}
                  onChange={(e) =>
                    setEditingSignal((prev) => prev && { ...prev, signal: { ...prev.signal, vorpraxis_info: e.target.value } })
                  }
                  className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                />
              </label>

              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Bewerbungszeitraum:" : "Application Window:"}</span>
                <input
                  value={editingSignal.signal.application_window}
                  onChange={(e) =>
                    setEditingSignal((prev) => prev && { ...prev, signal: { ...prev.signal, application_window: e.target.value } })
                  }
                  className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                />
              </label>

              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Kosten & Semesterbeitrag:" : "Semester Fee & Costs:"}</span>
                <input
                  value={editingSignal.signal.semester_fee}
                  onChange={(e) =>
                    setEditingSignal((prev) => prev && { ...prev, signal: { ...prev.signal, semester_fee: e.target.value } })
                  }
                  className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                />
              </label>

              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "Akkreditierung:" : "Accreditation:"}</span>
                <input
                  value={editingSignal.signal.accreditation}
                  onChange={(e) =>
                    setEditingSignal((prev) => prev && { ...prev, signal: { ...prev.signal, accreditation: e.target.value } })
                  }
                  className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                />
              </label>

              <label className="grid gap-1.5 text-xs font-semibold text-foreground">
                <span>{isDe ? "GEO-Positionierungs-Fazit:" : "GEO Positioning Summary:"}</span>
                <textarea
                  rows={3}
                  value={editingSignal.signal.geo_positioning_summary}
                  onChange={(e) =>
                    setEditingSignal((prev) => prev && { ...prev, signal: { ...prev.signal, geo_positioning_summary: e.target.value } })
                  }
                  className="rounded-xl border bg-background px-3 py-2 text-xs focus:border-primary focus:outline-none"
                />
              </label>

              <div className="flex items-center justify-end gap-2 pt-3 border-t">
                <button
                  type="button"
                  onClick={() => setEditingSignal(null)}
                  className="rounded-xl border px-3 py-2 text-xs font-semibold text-muted-foreground hover:bg-muted transition cursor-pointer"
                >
                  {isDe ? "Abbrechen" : "Cancel"}
                </button>
                <button
                  type="submit"
                  disabled={isSavingSignal}
                  className="rounded-xl bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground hover:opacity-90 transition disabled:opacity-50 cursor-pointer shadow-xs"
                >
                  {isSavingSignal ? (isDe ? "Wird gespeichert…" : "Saving…") : isDe ? "Signale speichern" : "Save Signals"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}
