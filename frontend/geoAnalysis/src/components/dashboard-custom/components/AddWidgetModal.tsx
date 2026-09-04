"use client";

import React, { useState, useEffect } from "react";
import {
  ArrowRight,
  BarChart3,
  Check,
  CheckCircle2,
  FileCheck2,
  FolderKanban,
  GraduationCap,
  Layers,
  LayoutGrid,
  PieChart,
  Plus,
  Scale,
  Search,
  Sparkles,
  TrendingUp,
  Trophy,
  X,
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { DashboardContextMap, DashboardScope, UserWidgetItem, WidgetCategory, WidgetDefinition } from "../types";
import { UniversalWidgetRenderer } from "../renderer/UniversalWidgetRenderer";
import { cn } from "@/lib/utils";

const ICON_MAP: Record<string, LucideIcon> = {
  FolderKanban,
  BarChart3,
  Scale,
  Layers,
  TrendingUp,
  PieChart,
  FileCheck2,
  Trophy,
  GraduationCap,
  Sparkles,
};

interface AddWidgetModalProps<S extends DashboardScope> {
  isOpen: boolean;
  scope: S;
  contextData: DashboardContextMap[S];
  locale?: string;
  onClose: () => void;
  availableWidgets: WidgetDefinition[];
  activeWidgets: UserWidgetItem[];
  onSelectWidget: (def: WidgetDefinition) => void;
}

export function AddWidgetModal<S extends DashboardScope>({
  isOpen,
  scope,
  contextData,
  locale = "en",
  onClose,
  availableWidgets,
  activeWidgets,
  onSelectWidget,
}: AddWidgetModalProps<S>) {
  const isDe = locale === "de";
  const [search, setSearch] = useState("");
  const [selectedCategory, setSelectedCategory] = useState<WidgetCategory | "all">("all");
  const [statusFilter, setStatusFilter] = useState<"all" | "available" | "added">("all");
  const [selectedWidgetId, setSelectedWidgetId] = useState<string>("");

  const activeWidgetIds = new Set(activeWidgets.map((w) => w.widgetId));

  const categories: { id: WidgetCategory | "all"; label: string; icon: LucideIcon }[] = [
    { id: "all", label: isDe ? "Alle Widgets" : "All Widgets", icon: LayoutGrid },
    { id: "kpi", label: isDe ? "KPI & Metriken" : "KPI Cards", icon: Sparkles },
    { id: "charts", label: isDe ? "Diagramme" : "Charts & Trends", icon: BarChart3 },
    { id: "intelligence", label: isDe ? "Intelligence" : "Intelligence", icon: Layers },
    { id: "actions", label: isDe ? "Aufgaben" : "Tasks & Actions", icon: FolderKanban },
    { id: "data_table", label: isDe ? "Tabellen" : "Data Tables", icon: FileCheck2 },
  ];

  const filteredWidgets = availableWidgets.filter((w) => {
    const isAdded = activeWidgetIds.has(w.id);
    const matchesCategory = selectedCategory === "all" || w.category === selectedCategory;
    const matchesSearch =
      !search ||
      w.title.toLowerCase().includes(search.toLowerCase()) ||
      (w.description || "").toLowerCase().includes(search.toLowerCase());
    const matchesStatus =
      statusFilter === "all" ||
      (statusFilter === "available" && !isAdded) ||
      (statusFilter === "added" && isAdded);

    return matchesCategory && matchesSearch && matchesStatus;
  });

  useEffect(() => {
    if (filteredWidgets.length > 0) {
      if (!filteredWidgets.some((w) => w.id === selectedWidgetId)) {
        setSelectedWidgetId(filteredWidgets[0].id);
      }
    } else {
      setSelectedWidgetId("");
    }
  }, [selectedCategory, search, statusFilter, filteredWidgets, selectedWidgetId]);

  if (!isOpen) return null;

  const selectedWidget =
    availableWidgets.find((w) => w.id === selectedWidgetId) || filteredWidgets[0];
  const isSelectedAdded = selectedWidget ? activeWidgetIds.has(selectedWidget.id) : false;

  const getCategoryBadgeClass = (category: string) => {
    switch (category) {
      case "kpi":
        return "bg-primary/10 text-primary border-primary/20";
      case "charts":
        return "bg-blue-500/10 text-blue-600 dark:text-blue-400 border-blue-500/20";
      case "intelligence":
        return "bg-purple-500/10 text-purple-600 dark:text-purple-400 border-purple-500/20";
      case "actions":
        return "bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/20";
      case "data_table":
        return "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/20";
      default:
        return "bg-muted text-muted-foreground border-border";
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-2 md:p-6 select-none">
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-slate-950/75 backdrop-blur-xs transition-opacity animate-in fade-in-0 duration-200"
        onClick={onClose}
      />

      {/* Large 2-Column Modal Box */}
      <div className="relative z-10 w-[95vw] max-w-7xl h-[88vh] max-h-[850px] rounded-3xl border bg-card shadow-2xl overflow-hidden flex flex-col animate-in zoom-in-95 duration-200">
        {/* Modal Header */}
        <div className="border-b px-6 py-4 flex items-center justify-between bg-card shrink-0">
          <div className="flex items-center gap-3">
            <div className="size-10 rounded-2xl bg-primary/10 text-primary flex items-center justify-center shadow-2xs border border-primary/20">
              <LayoutGrid size={20} />
            </div>
            <div>
              <h2 className="text-base font-bold text-foreground">
                {isDe ? "Widget-Katalog" : "Widget Catalog"}
              </h2>
              <p className="text-xs text-muted-foreground">
                {isDe
                  ? "Wählen Sie Widgets für Ihr 12-Spalten-Dashboard-Layout aus"
                  : "Select widgets to add to your 12-column custom dashboard layout"}
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={onClose}
            className="size-8 rounded-full bg-muted/60 text-muted-foreground hover:bg-muted hover:text-foreground flex items-center justify-center transition-colors cursor-pointer"
            aria-label="Close"
          >
            <X size={16} />
          </button>
        </div>

        {/* Modal Body: 2 Columns (4 : 8 Ratio) */}
        <div className="grid grid-cols-1 lg:grid-cols-12 flex-1 min-h-0 overflow-hidden">
          {/* Left Column: Search, Category Filters, Status Tabs & Widget List */}
          <div className="lg:col-span-4 border-r flex flex-col bg-background min-h-0 h-full overflow-hidden">
            {/* Search Input */}
            <div className="p-3 border-b shrink-0">
              <div className="relative flex items-center">
                <Search size={15} className="absolute left-3 text-muted-foreground pointer-events-none" />
                <input
                  type="text"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder={
                    isDe
                      ? "Widgets suchen..."
                      : "Search widgets by title or description..."
                  }
                  className="w-full rounded-xl border bg-muted/30 py-2 pl-9 pr-8 text-xs font-medium text-foreground placeholder:text-muted-foreground focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/20"
                />
                {search && (
                  <button
                    type="button"
                    onClick={() => setSearch("")}
                    className="absolute right-2.5 text-muted-foreground hover:text-foreground cursor-pointer"
                  >
                    <X size={13} />
                  </button>
                )}
              </div>
            </div>

            {/* Category Pills */}
            <div className="p-2 border-b bg-muted/20 flex flex-wrap gap-1 shrink-0">
              {categories.map((cat) => {
                const Icon = cat.icon;
                const isActive = selectedCategory === cat.id;
                return (
                  <button
                    key={cat.id}
                    type="button"
                    onClick={() => setSelectedCategory(cat.id)}
                    className={cn(
                      "flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[11px] font-semibold transition cursor-pointer border",
                      isActive
                        ? "bg-primary text-primary-foreground border-primary shadow-2xs"
                        : "bg-background text-muted-foreground border-border/60 hover:text-foreground hover:bg-muted/60",
                    )}
                  >
                    <Icon size={11} />
                    <span>{cat.label}</span>
                  </button>
                );
              })}
            </div>

            {/* Status Filter Sub-Bar (All / Available / Added) */}
            <div className="px-3 py-1.5 border-b bg-muted/10 flex items-center justify-between text-[11px] shrink-0">
              <div className="flex items-center gap-1">
                {(["all", "available", "added"] as const).map((st) => (
                  <button
                    key={st}
                    type="button"
                    onClick={() => setStatusFilter(st)}
                    className={cn(
                      "rounded-lg px-2 py-0.5 font-medium transition cursor-pointer",
                      statusFilter === st
                        ? "bg-muted font-bold text-foreground"
                        : "text-muted-foreground hover:text-foreground",
                    )}
                  >
                    {st === "all"
                      ? isDe ? "Alle" : "All"
                      : st === "available"
                        ? isDe ? "Verfügbar" : "Available"
                        : isDe ? "Aktiv" : "Added"}
                  </button>
                ))}
              </div>
              <span className="text-[10px] text-muted-foreground font-mono">
                {filteredWidgets.length} {isDe ? "Ergebnisse" : "widgets"}
              </span>
            </div>

            {/* Scrollable Widget Cards List */}
            <div className="flex-1 min-h-0 overflow-y-auto p-2.5 space-y-1.5">
              {filteredWidgets.length === 0 ? (
                <div className="py-16 text-center text-xs text-muted-foreground">
                  <LayoutGrid size={32} className="mx-auto mb-2 opacity-30" />
                  <p>{isDe ? "Keine Widgets gefunden." : "No widgets found matching filter."}</p>
                </div>
              ) : (
                filteredWidgets.map((w) => {
                  const Icon = (w.iconName && ICON_MAP[w.iconName]) || Sparkles;
                  const isAdded = activeWidgetIds.has(w.id);
                  const isSelected = selectedWidgetId === w.id;

                  return (
                    <div
                      key={w.id}
                      onClick={() => setSelectedWidgetId(w.id)}
                      className={cn(
                        "group flex items-center justify-between gap-3 p-3 rounded-2xl border transition-all cursor-pointer",
                        isAdded
                          ? isSelected
                            ? "border-emerald-500 bg-emerald-500/10 ring-2 ring-emerald-500/20 shadow-2xs"
                            : "border-emerald-500/40 bg-emerald-500/[0.04] hover:bg-emerald-500/[0.08]"
                          : isSelected
                            ? "border-primary bg-primary/[0.08] ring-2 ring-primary/20 shadow-2xs"
                            : "border-border/60 bg-card hover:border-border hover:bg-muted/40",
                      )}
                    >
                      <div className="flex items-center gap-3 min-w-0">
                        <div
                          className={cn(
                            "size-8 shrink-0 rounded-xl flex items-center justify-center transition-colors shadow-2xs",
                            isAdded
                              ? "bg-emerald-500 text-white"
                              : isSelected
                                ? "bg-primary text-primary-foreground"
                                : "bg-muted text-muted-foreground group-hover:text-foreground",
                          )}
                        >
                          {isAdded ? <Check size={15} /> : <Icon size={15} />}
                        </div>

                        <div className="min-w-0 space-y-0.5">
                          <h4 className="text-xs font-bold text-foreground truncate">{w.title}</h4>
                          <p className="text-[11px] text-muted-foreground truncate">{w.description}</p>
                        </div>
                      </div>

                      <div className="flex items-center gap-2 shrink-0">
                        <span
                          className={cn(
                            "rounded-md border px-1.5 py-0.5 text-[9px] font-bold uppercase",
                            getCategoryBadgeClass(w.category),
                          )}
                        >
                          {w.category}
                        </span>

                        {isAdded ? (
                          <span
                            className="size-6 rounded-full bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 flex items-center justify-center"
                            title={isDe ? "Bereits auf dem Dashboard" : "Already added"}
                          >
                            <Check size={13} />
                          </span>
                        ) : (
                          <button
                            type="button"
                            onClick={(e) => {
                              e.stopPropagation();
                              onSelectWidget(w);
                            }}
                            className="size-6 rounded-full border border-primary/40 bg-primary/10 text-primary hover:bg-primary hover:text-primary-foreground flex items-center justify-center transition-colors cursor-pointer shadow-2xs"
                            title={isDe ? "Zum Dashboard hinzufügen" : "Quick Add"}
                          >
                            <Plus size={13} />
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })
              )}
            </div>
          </div>

          {/* Right Column: Spacious Live Interactive Preview */}
          <div className="lg:col-span-8 flex flex-col justify-between p-6 bg-muted/[0.08] min-h-0 h-full overflow-hidden">
            {selectedWidget ? (
              <>
                <div className="flex-1 flex flex-col min-h-0 overflow-hidden">
                  {/* Top Selected Header */}
                  <div className="flex items-start justify-between gap-4 shrink-0 pb-1">
                    <div className="space-y-1 min-w-0">
                      <div className="flex items-center gap-2.5">
                        <h3 className="text-lg font-bold text-foreground truncate">
                          {selectedWidget.title}
                        </h3>
                        <span
                          className={cn(
                            "rounded-md border px-2 py-0.5 text-[10px] font-bold uppercase",
                            getCategoryBadgeClass(selectedWidget.category),
                          )}
                        >
                          {selectedWidget.category}
                        </span>
                      </div>
                      <p className="text-xs text-muted-foreground">{selectedWidget.description}</p>
                    </div>

                    <span className="rounded-xl border border-primary/20 bg-primary/10 px-3.5 py-1 text-xs font-bold text-primary shrink-0">
                      Span: {selectedWidget.defaultColSpan || 6} Cols · {selectedWidget.defaultRowSpan || 2} Rows
                    </span>
                  </div>

                  {/* Interactive Live Preview Box */}
                  <div className="mt-4 flex-1 min-h-[360px] rounded-3xl border bg-card shadow-xs overflow-hidden flex flex-col">
                    <div className="bg-muted/40 px-5 py-2.5 border-b flex items-center justify-between shrink-0">
                      <span className="text-xs font-bold text-foreground flex items-center gap-2">
                        <Sparkles size={14} className="text-primary" />
                        <span>{isDe ? "Live-Vorschau" : "Live Preview"}</span>
                      </span>
                      <span className="text-[10px] font-mono text-muted-foreground rounded-md bg-muted px-2.5 py-0.5">
                        {isDe ? "Interaktive Demo" : "Interactive Demo"}
                      </span>
                    </div>

                    <div className="flex-1 min-h-0 overflow-y-auto p-5 flex flex-col justify-center">
                      <UniversalWidgetRenderer
                        scope={scope}
                        widgetId={selectedWidget.id}
                        contextData={contextData}
                      />
                    </div>
                  </div>
                </div>

                {/* Bottom Action Footer */}
                <div className="mt-4 pt-3.5 border-t bg-card/90 backdrop-blur-xs -mx-6 -mb-6 p-4 px-6 flex items-center justify-between shrink-0">
                  <div className="text-xs">
                    {isSelectedAdded ? (
                      <span className="text-emerald-600 dark:text-emerald-400 font-semibold flex items-center gap-1.5">
                        <CheckCircle2 size={16} />
                        <span>
                          {isDe
                            ? "Aktuell auf Ihrem Dashboard aktiv"
                            : "Currently Active on your Dashboard"}
                        </span>
                      </span>
                    ) : (
                      <span className="text-muted-foreground">
                        {isDe
                          ? "Klicken Sie auf Hinzufügen, um das Widget zu platzieren."
                          : "Click button to append this widget to your custom dashboard."}
                      </span>
                    )}
                  </div>

                  <div className="flex items-center gap-2.5">
                    <button
                      type="button"
                      onClick={onClose}
                      className="rounded-xl border bg-background px-4 py-2 text-xs font-semibold text-foreground hover:bg-muted transition cursor-pointer"
                    >
                      {isDe ? "Schließen" : "Close"}
                    </button>

                    <button
                      type="button"
                      disabled={isSelectedAdded}
                      onClick={() => onSelectWidget(selectedWidget)}
                      className={cn(
                        "inline-flex items-center gap-1.5 rounded-xl px-5 py-2 text-xs font-bold transition shadow-xs cursor-pointer",
                        isSelectedAdded
                          ? "bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 cursor-not-allowed opacity-90"
                          : "bg-primary text-primary-foreground hover:opacity-90 active:scale-95",
                      )}
                    >
                      {isSelectedAdded ? (
                        <>
                          <Check size={14} />
                          <span>{isDe ? "Bereits hinzugefügt" : "Added"}</span>
                        </>
                      ) : (
                        <>
                          <Plus size={14} />
                          <span>{isDe ? "Zum Dashboard hinzufügen" : "Add to Dashboard"}</span>
                          <ArrowRight size={13} />
                        </>
                      )}
                    </button>
                  </div>
                </div>
              </>
            ) : (
              <div className="py-24 text-center text-xs text-muted-foreground m-auto">
                <LayoutGrid size={44} className="mx-auto mb-2 opacity-30" />
                <h4 className="text-base font-bold text-foreground">
                  {isDe ? "Wählen Sie ein Widget" : "Select a Widget"}
                </h4>
                <p className="mt-1 max-w-sm">
                  {isDe
                    ? "Wählen Sie ein Widget aus der linken Liste, um eine Live-Vorschau zu sehen."
                    : "Choose a widget from the left list to see its live preview."}
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
