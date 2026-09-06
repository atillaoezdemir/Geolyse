"use client";

import { useState } from "react";
import Link from "next/link";
import {
  Sparkles,
  Bot,
  User,
  ArrowRight,
  ShieldCheck,
  Send,
  ChevronRight,
  Database,
  Lock,
  RotateCw,
  MessageSquare,
  FolderPlus,
  Compass,
  GraduationCap,
  SlidersHorizontal,
  Move,
  CheckCircle2,
  GripVertical,
  Check,
  RotateCcw,
  ChevronLeft,
  BookOpen,
  ArrowUpRight,
  Plus,
  Minus,
  TrendingUp,
  FileText,
  Award,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { DashboardCustomizerSection } from "./dashboard-customizer-section";

interface GeobotCopilotSectionProps {
  isDe: boolean;
  locale: string;
}

interface ConversationScenario {
  id: string;
  badgeDe: string;
  badgeEn: string;
  titleDe: string;
  titleEn: string;
  icon: typeof MessageSquare;
  userPromptDe: string;
  userPromptEn: string;
  responseStepsDe: {
    intro: string;
    step1Title: string;
    step1Bullets: string[];
    step2Title: string;
    step2Bullets: string[];
    step3Title: string;
    step3Bullets: string[];
    note: string;
  };
  responseStepsEn: {
    intro: string;
    step1Title: string;
    step1Bullets: string[];
    step2Title: string;
    step2Bullets: string[];
    step3Title: string;
    step3Bullets: string[];
    note: string;
  };
  sources: { titleDe: string; titleEn: string }[];
  quickActions: { titleDe: string; titleEn: string; href?: string }[];
  suggestedFollowUpsDe: string[];
  suggestedFollowUpsEn: string[];
}

const SCENARIOS: ConversationScenario[] = [
  {
    id: "dashboard-customizer",
    badgeDe: "Allgemeine Hilfe",
    badgeEn: "General Help",
    titleDe: "★ Dashboard anpassen",
    titleEn: "★ Customize Dashboard",
    icon: SlidersHorizontal,
    userPromptDe: "Wie kann ich das Dashboard anpassen und eigene Widgets anordnen?",
    userPromptEn: "How can I customize the dashboard and rearrange custom widgets?",
    responseStepsDe: {
      intro: "Um das Dashboard in GEOlyse an Ihre Hochschule anzupassen und zu konfigurieren, führen Sie bitte folgende Schritte aus:",
      step1Title: "1. Anpassungsmodus aktivieren:",
      step1Bullets: [
        "Klicken Sie in der oberen Aktionsleiste auf die orangefarbene Schaltfläche „Dashboard anpassen“.",
        "Das Dashboard schaltet in den interaktiven Bearbeitungsmodus (Raster-Rasterung wird sichtbar).",
      ],
      step2Title: "2. Widgets anordnen & verwalten:",
      step2Bullets: [
        "Verschieben: Ziehen Sie beliebige Widgets per Drag & Drop an die gewünschte Position.",
        "Größe ändern: Passen Sie die Breite der Widget-Karten flexibel an (1- oder 2-spaltig).",
        "Widgets hinzufügen: Wählen Sie aus dem Widget-Katalog aus über 24 Modulen (z.B. Zitationsradar, PDF-Dokumentenanalyse, Benchmark-Rangliste).",
      ],
      step3Title: "3. Layout speichern:",
      step3Bullets: [
        "Klicken Sie auf „Layout speichern“, um Ihre persönliche Ansicht für Ihr Profil dauerhaft zu sichern.",
      ],
      note: "Hinweis: Das Anpassen des Dashboards aktualisiert Ihre Live-Telemetrie sofort und kann jederzeit auf die Standardansicht zurückgesetzt werden.",
    },
    responseStepsEn: {
      intro: "To customize and configure your GEOlyse university dashboard, please follow these steps:",
      step1Title: "1. Enable Edit Mode:",
      step1Bullets: [
        "Click the orange 'Customize Dashboard' button in the top action bar.",
        "The dashboard enters interactive edit mode with active grid snapping.",
      ],
      step2Title: "2. Rearrange & Manage Widgets:",
      step2Bullets: [
        "Move: Drag and drop any widget card to your desired position.",
        "Resize: Expand cards across single or double column slots.",
        "Add Widgets: Choose from over 24 specialized modules in the catalog (e.g. Citation Radar, PDF Intelligence, Benchmark Leaderboard).",
      ],
      step3Title: "3. Save Layout:",
      step3Bullets: [
        "Click 'Save Layout' to persist your personalized configuration.",
      ],
      note: "Note: Customizations update your live telemetry view immediately and can be reset to defaults at any time.",
    },
    sources: [
      { titleDe: "Hilfe: Dashboard anpassen & Widgets verwalten", titleEn: "Help: Customize Dashboard & Manage Widgets" },
      { titleDe: "Hilfe: Widget-Katalog & Metriken", titleEn: "Help: Widget Catalog & Metrics" },
      { titleDe: "Hilfe: Rollenbasierte Layouts", titleEn: "Help: Role-Based Layouts" },
    ],
    quickActions: [
      { titleDe: "Dashboard anpassen", titleEn: "Customize Dashboard", href: "#dashboard" },
      { titleDe: "Widget-Katalog durchsuchen", titleEn: "Explore Widget Catalog", href: "#dashboard" },
      { titleDe: "Layout auf Standard zurücksetzen", titleEn: "Reset Layout to Default", href: "#dashboard" },
    ],
    suggestedFollowUpsDe: [
      "Welche Widgets stehen im Katalog zur Verfügung?",
      "Kann ich das Layout für andere Benutzer freigeben?",
      "Wie erstelle ich ein neues Projekt?",
    ],
    suggestedFollowUpsEn: [
      "Which widgets are available in the catalog?",
      "Can I export the layout for faculty members?",
      "How do I create a new project?",
    ],
  },
  {
    id: "project-setup",
    badgeDe: "Allgemeine Hilfe",
    badgeEn: "General Help",
    titleDe: "Neues Projekt erstellen",
    titleEn: "Create New Project",
    icon: FolderPlus,
    userPromptDe: "Wie erstelle ich ein neues Projekt für unsere Hochschule und starte den ersten Audit?",
    userPromptEn: "How do I create a new project for our university and start the first audit?",
    responseStepsDe: {
      intro: "Um ein neues Projekt in GEOlyse zu erstellen und zu konfigurieren, führen Sie bitte folgende Schritte aus:",
      step1Title: "1. Projekt anlegen:",
      step1Bullets: [
        "Navigieren Sie in der Seitenleiste zum Menüpunkt „Projekte“ und klicken Sie auf „Neues Projekt“.",
        "Tragen Sie die kanonische Start-URL Ihrer Hochschule ein (z.B. https://thws.de).",
        "Wählen Sie optionale Crawl-Parameter (z.B. Seitenlimit oder PDF-Modulhandbuch-Filter).",
      ],
      step2Title: "2. Automatisierten Audit starten:",
      step2Bullets: [
        "Klicken Sie in der Projektübersicht im oberen Aktionsbereich auf „Analyse starten“.",
        "Der asynchrone Crawler erfasst HTML-Seiten und extrahiert Modulhandbücher automatisch.",
      ],
      step3Title: "3. Ergebnisse auswerten:",
      step3Bullets: [
        "Sobald der Status auf „Completed“ wechselt, erscheinen der 0-100 GEO-Score und KI-Zitationsdaten.",
      ],
      note: "Hinweis: Das Anlegen eines Projekts startet nicht automatisch einen Analyselauf; dieser wird manuell angestoßen, um die Basiswerte zu generieren.",
    },
    responseStepsEn: {
      intro: "To create and configure a new project in GEOlyse, please follow these steps:",
      step1Title: "1. Create Project:",
      step1Bullets: [
        "Navigate to 'Projects' in the sidebar and click 'New Project'.",
        "Enter your university's canonical root URL (e.g. https://thws.de).",
        "Configure optional crawl parameters (e.g. page depth or PDF handbook filters).",
      ],
      step2Title: "2. Start Automated Audit:",
      step2Bullets: [
        "Click 'Start Analysis' in the project overview header.",
        "The async crawler indexes pages and extracts course handbooks automatically.",
      ],
      step3Title: "3. Review Results:",
      step3Bullets: [
        "As soon as the status switches to 'Completed', your 0-100 GEO score and AI citation benchmarks appear.",
      ],
      note: "Note: Creating a project does not auto-start a crawl; it must be launched manually to establish initial baselines.",
    },
    sources: [
      { titleDe: "Hilfe: Neues Projekt erstellen", titleEn: "Help: Create New Project" },
      { titleDe: "Hilfe: Projekt ohne bisherige Analyseergebnisse", titleEn: "Help: Projects Without Initial Audit" },
      { titleDe: "Hilfe: Nicht unterstützte URL-Typen", titleEn: "Help: Unsupported URL Types" },
    ],
    quickActions: [
      { titleDe: "Projekt jetzt anlegen", titleEn: "Create Project Now", href: "/projects/new" },
      { titleDe: "Alle Projekte anzeigen", titleEn: "View All Projects", href: "/projects" },
      { titleDe: "Projektformular vorbereiten", titleEn: "Prepare Project Form", href: "/projects/new" },
    ],
    suggestedFollowUpsDe: [
      "Wie lange dauert der erste Crawl-Vorgang?",
      "Können auch PDF-Dateien durchsucht werden?",
      "Wie passe ich das Dashboard an?",
    ],
    suggestedFollowUpsEn: [
      "How long does the initial crawl take?",
      "Can PDF module handbooks be indexed?",
      "How can I customize the dashboard?",
    ],
  },
  {
    id: "geo-vs-seo",
    badgeDe: "Paradigmenwechsel",
    badgeEn: "Paradigm Shift",
    titleDe: "GEO vs. Klassisches SEO",
    titleEn: "GEO vs. Traditional SEO",
    icon: Compass,
    userPromptDe: "Was ist der genaue Unterschied zwischen klassischem SEO und Generative Engine Optimization (GEO)?",
    userPromptEn: "What is the exact difference between traditional SEO and Generative Engine Optimization (GEO)?",
    responseStepsDe: {
      intro: "Der Unterschied zwischen SEO und GEO markiert den fundamentalen Wandel von Link-Listen zu generierten Antworten:",
      step1Title: "1. Klassisches SEO (Gestern):",
      step1Bullets: [
        "Ziel: Unter den ersten 10 blauen Links einer Google-Ergebnisseite landen.",
        "Fokus: Keyword-Häufigkeit, Backlinks und Klickraten (CTR).",
        "Nutzerverhalten: Suchende müssen Dutzende Seiten manuell öffnen und vergleichen.",
      ],
      step2Title: "2. Generative Engine Optimization (Heute):",
      step2Bullets: [
        "Ziel: Direkte Synthese und Zitation durch LLMs (Perplexity, ChatGPT, Gemini, Claude).",
        "Fokus: Strukturierte Schema.org JSON-LD Wissensgraphen und verifizierte Faktenkonsistenz.",
        "Nutzerverhalten: Studierende und Partner erhalten eine fertige Antwort mit direkten Quellennachweisen.",
      ],
      step3Title: "3. Warum Universitäten GEO brauchen:",
      step3Bullets: [
        "Ohne semantische Strukturierung werden Studiengangsdetails von KI-Modellen ignoriert oder halluziniert.",
      ],
      note: "Hinweis: GEOlyse misst nicht mehr Rankings, sondern Prompt-Recall, Zitationsautorität und Faktenabdeckung.",
    },
    responseStepsEn: {
      intro: "The difference between SEO and GEO reflects the fundamental shift from blue link lists to generated AI answers:",
      step1Title: "1. Traditional SEO (Legacy):",
      step1Bullets: [
        "Goal: Rank among the top 10 blue links on Google SERPs.",
        "Focus: Keyword repetition, backlinks, and click-through rates.",
        "Behavior: Students manually browse and compare dozens of tabs.",
      ],
      step2Title: "2. Generative Engine Optimization (Modern):",
      step2Bullets: [
        "Goal: Direct fact synthesis and citation across LLMs (Perplexity, ChatGPT, Gemini, Claude).",
        "Focus: Structured Schema.org JSON-LD knowledge graphs and fact density.",
        "Behavior: Students receive complete generated answers with authoritative source citations.",
      ],
      step3Title: "3. Why Campus Domains Need GEO:",
      step3Bullets: [
        "Without structured graphs, academic programs risk being omitted or hallucinated by neural search engines.",
      ],
      note: "Note: GEOlyse measures prompt recall, citation authority, and fact density rather than legacy SERP ranks.",
    },
    sources: [
      { titleDe: "GEOlyse Forschungspapier (THWS 2026)", titleEn: "GEOlyse Research Paper (THWS 2026)" },
      { titleDe: "Princeton/Stanford Semantic Search Index", titleEn: "Princeton/Stanford Semantic Search Index" },
      { titleDe: "Perplexity Citation Benchmark", titleEn: "Perplexity Citation Benchmark" },
    ],
    quickActions: [
      { titleDe: "GEO-Paradigma im Detail lesen", titleEn: "Read GEO Paradigm Details", href: "#what-is-geo" },
      { titleDe: "Zitationsbenchmark ansehen", titleEn: "View Citation Benchmark", href: "#features" },
    ],
    suggestedFollowUpsDe: [
      "Welche KI-Engines werden von GEOlyse auditiert?",
      "Wie wird der GEO-Score berechnet?",
    ],
    suggestedFollowUpsEn: [
      "Which AI engines are audited by GEOlyse?",
      "How is the GEO score calculated?",
    ],
  },
  {
    id: "master-ai",
    badgeDe: "Audit & Schema",
    badgeEn: "Audit & Schema",
    titleDe: "Master AI Zitationsanalyse",
    titleEn: "Master AI Citation Audit",
    icon: GraduationCap,
    userPromptDe: "Wie können wir die Zitationsquote für den Master Artificial Intelligence in Perplexity steigern?",
    userPromptEn: "How can we increase the citation rate for the Master Artificial Intelligence in Perplexity?",
    responseStepsDe: {
      intro: "Analyse der Studiengangsseite thws.de/master-ai und des 64-seitigen Modulhandbuchs:",
      step1Title: "1. Diagnose & Engpass:",
      step1Bullets: [
        "Perplexity und SearchGPT greifen derzeit nur auf allgemeine Newsmeldungen zurück.",
        "Zulassungsvoraussetzungen (210 ECTS, B.Sc. Informatik) sind in einer unstrukturierten PDF-Tabelle eingeschlossen.",
      ],
      step2Title: "2. Lösung per Schema.org:",
      step2Bullets: [
        "Injektion eines validierten EducationalOccupationalProgram JSON-LD Wissensgraphen in den HTML-Header.",
        "Direkte Verknüpfung der Module (Deep Learning, Generative AI) als strukturierte 'hasCourse'-Elemente.",
      ],
      step3Title: "3. Prognose:",
      step3Bullets: [
        "+52 % prognostizierter Zitationsgewinn in generativen Suchmodellen innerhalb von 14 Tagen.",
      ],
      note: "Hinweis: Die Schema-Definition kann direkt über die GEOlyse-Aktionen in Ihr CMS übertragen werden.",
    },
    responseStepsEn: {
      intro: "Audit of degree landing page thws.de/master-ai and the 64-page course handbook:",
      step1Title: "1. Diagnosis & Bottleneck:",
      step1Bullets: [
        "Perplexity and SearchGPT currently pull generic news articles rather than program specifics.",
        "Admission prerequisites (210 ECTS, B.Sc. CS) are locked in an unindexed PDF table.",
      ],
      step2Title: "2. Schema.org Solution:",
      step2Bullets: [
        "Inject validated EducationalOccupationalProgram JSON-LD metadata into the HTML header.",
        "Directly link course units (Deep Learning, Generative AI) as structured 'hasCourse' nodes.",
      ],
      step3Title: "3. Projected Outcome:",
      step3Bullets: [
        "+52% predicted citation recall improvement across neural search models within 14 days.",
      ],
      note: "Note: The schema definition can be transferred directly to your CMS via GEOlyse actions.",
    },
    sources: [
      { titleDe: "thws.de/master-ai (HTTP 200)", titleEn: "thws.de/master-ai (HTTP 200)" },
      { titleDe: "Perplexity Citation Telemetry (Recall: 41.8%)", titleEn: "Perplexity Citation Telemetry (Recall: 41.8%)" },
      { titleDe: "Modulhandbuch_SPO2025.pdf (Extrahiert)", titleEn: "Modulhandbuch_SPO2025.pdf (Extracted)" },
    ],
    quickActions: [
      { titleDe: "JSON-LD Schema generieren", titleEn: "Generate JSON-LD Schema", href: "/dashboard" },
      { titleDe: "Crawl-Logbuch für Master AI prüfen", titleEn: "Inspect Crawl Log for Master AI", href: "/dashboard" },
    ],
    suggestedFollowUpsDe: [
      "Wie sieht der generierte JSON-LD Code aus?",
      "Wie schneidet die TU München im Vergleich ab?",
    ],
    suggestedFollowUpsEn: [
      "What does the generated JSON-LD code look like?",
      "How does TU Munich compare?",
    ],
  },
];

// Interactive Playground Demo Widgets
export type WidgetSize = "sm" | "md" | "lg";

interface DemoWidget {
  id: string;
  titleDe: string;
  titleEn: string;
  categoryDe: string;
  categoryEn: string;
  size: WidgetSize;
}

const INITIAL_WIDGETS: DemoWidget[] = [
  {
    id: "geo-score",
    titleDe: "GEO-Score Gesamtindex (0-100)",
    titleEn: "Overall GEO Score Index (0-100)",
    categoryDe: "Kernmetrik & Historie",
    categoryEn: "Core Metric & History",
    size: "sm",
  },
  {
    id: "citation-flow",
    titleDe: "Perplexity & SearchGPT Zitations-Flow",
    titleEn: "Perplexity & SearchGPT Citation Flow",
    categoryDe: "KI-Engine Monitor",
    categoryEn: "AI Engine Monitor",
    size: "sm",
  },
  {
    id: "pdf-intelligence",
    titleDe: "PDF-Modulhandbuch Extraktor",
    titleEn: "PDF Course Handbook Extractor",
    categoryDe: "Dokumentenanalyse & RAG",
    categoryEn: "Document Intelligence & RAG",
    size: "sm",
  },
  {
    id: "benchmark-leaderboard",
    titleDe: "Akademische Benchmark-Rangliste",
    titleEn: "Academic Benchmark Leaderboard",
    categoryDe: "Wettbewerbsradar & Delta",
    categoryEn: "Peer Benchmark & Delta",
    size: "sm",
  },
];

export function GeobotCopilotSection({ isDe, locale }: GeobotCopilotSectionProps) {
  // Scenario #1 (Dashboard Customizer) is the default open scenario
  const [activeScenarioId, setActiveScenarioId] = useState<string>("dashboard-customizer");

  // Interactive Demo Playground state
  const [widgets, setWidgets] = useState<DemoWidget[]>(INITIAL_WIDGETS);
  const [isEditMode, setIsEditMode] = useState(true);
  const [draggedId, setDraggedId] = useState<string | null>(null);
  const [isSaved, setIsSaved] = useState(false);

  const currentScenario =
    SCENARIOS.find((s) => s.id === activeScenarioId) || SCENARIOS[0];

  const steps = isDe ? currentScenario.responseStepsDe : currentScenario.responseStepsEn;

  // HTML5 Drag & Drop handlers for the interactive dashboard
  const handleDragStart = (e: React.DragEvent, id: string) => {
    if (!isEditMode) return;
    setDraggedId(id);
    e.dataTransfer.setData("text/plain", id);
    e.dataTransfer.effectAllowed = "move";
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = "move";
  };

  const handleDrop = (e: React.DragEvent, targetId: string) => {
    e.preventDefault();
    if (!draggedId || draggedId === targetId) return;

    setWidgets((prev) => {
      const sourceIndex = prev.findIndex((w) => w.id === draggedId);
      const targetIndex = prev.findIndex((w) => w.id === targetId);
      if (sourceIndex === -1 || targetIndex === -1) return prev;

      const newArr = [...prev];
      const [removed] = newArr.splice(sourceIndex, 1);
      newArr.splice(targetIndex, 0, removed);
      return newArr;
    });
    setDraggedId(null);
  };

  const moveWidget = (id: string, direction: -1 | 1) => {
    setWidgets((prev) => {
      const idx = prev.findIndex((w) => w.id === id);
      const newIdx = idx + direction;
      if (newIdx < 0 || newIdx >= prev.length) return prev;
      const newArr = [...prev];
      const [item] = newArr.splice(idx, 1);
      newArr.splice(newIdx, 0, item);
      return newArr;
    });
  };

  const setWidgetSize = (id: string, size: WidgetSize) => {
    setWidgets((prev) => prev.map((w) => (w.id === id ? { ...w, size } : w)));
  };

  const stepSize = (id: string, direction: -1 | 1) => {
    const order: WidgetSize[] = ["sm", "md", "lg"];
    setWidgets((prev) =>
      prev.map((w) => {
        if (w.id !== id) return w;
        const currentIdx = order.indexOf(w.size);
        const nextIdx = Math.max(0, Math.min(order.length - 1, currentIdx + direction));
        return { ...w, size: order[nextIdx] };
      })
    );
  };

  const cycleSize = (id: string) => {
    setWidgets((prev) =>
      prev.map((w) => {
        if (w.id !== id) return w;
        const next: WidgetSize = w.size === "sm" ? "md" : w.size === "md" ? "lg" : "sm";
        return { ...w, size: next };
      })
    );
  };

  const setAllSizes = (size: WidgetSize) => {
    setWidgets((prev) => prev.map((w) => ({ ...w, size })));
  };

  const handleResetLayout = () => {
    setWidgets(INITIAL_WIDGETS);
  };

  const handleSaveLayout = () => {
    setIsSaved(true);
    setTimeout(() => setIsSaved(false), 2400);
  };

  return (
    <>
    <section
      id="geobot"
      className="relative w-full scroll-mt-28 overflow-hidden border-t border-slate-200/80 bg-[#f8fafc] py-20 text-slate-900 transition-colors dark:border-white/10 dark:bg-[#050709] dark:text-[#e1e0cc] sm:py-28"
    >
      {/* Dynamic ambient lighting */}
      <div className="pointer-events-none absolute -top-40 right-10 size-[500px] rounded-full bg-[#f45d12]/10 blur-[130px] dark:bg-[#f45d12]/15" />
      <div className="pointer-events-none absolute -bottom-40 left-10 size-[500px] rounded-full bg-blue-500/5 blur-[130px] dark:bg-blue-500/10" />

      <div className="container mx-auto px-3 sm:px-6 lg:px-8 max-w-7xl relative z-10">
        
        {/* Section Headline */}
        <div className="text-center max-w-3xl mx-auto mb-12 sm:mb-16">
          <div className="inline-flex items-center gap-2 rounded-full border border-[#f45d12]/30 bg-[#f45d12]/10 px-4 py-1.5 text-xs font-bold text-[#f45d12] shadow-xs mb-4">
            <Bot className="size-4 animate-pulse" />
            <span>{isDe ? "Autonomer KI-Copilot im Workspace" : "Autonomous AI Copilot in Workspace"}</span>
          </div>

          <h2 className="text-3xl sm:text-4xl lg:text-5xl font-black tracking-tight text-slate-900 dark:text-white leading-[1.15]">
            {isDe ? (
              <>
                GEObot: Ihr intelligenter Berater für{" "}
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#f45d12] via-amber-500 to-[#f45d12]">
                  Hochschul-GEO
                </span>
              </>
            ) : (
              <>
                GEObot: Your Intelligent Campus{" "}
                <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#f45d12] via-amber-500 to-[#f45d12]">
                  GEO Copilot
                </span>
              </>
            )}
          </h2>

          <p className="mt-4 text-base sm:text-lg text-slate-600 dark:text-white/70 leading-relaxed">
            {isDe
              ? "Erleben Sie den echten GEOlyse-Copiloten in Aktion: Fragen Sie GEObot nach Dashboard-Anpassungen, Projekt-Setup, Zitations-Audits oder dem Paradigmenwechsel von SEO zu GEO."
              : "Experience the authentic GEOlyse Copilot in action: Ask GEObot about dashboard customization, project setup, citation audits, or the paradigm shift from SEO to GEO."}
          </p>
        </div>

        {/* 1. AUTHENTIC GEOBOT COPILOT WINDOW (Direct reproduction of the real in-app Copilot drawer) */}
        <div className="relative mx-auto rounded-2xl sm:rounded-3xl border border-slate-300/80 bg-white/95 text-slate-800 shadow-2xl backdrop-blur-xl dark:border-white/15 dark:bg-[#070b10] dark:text-white overflow-hidden transition-all ring-1 ring-slate-900/5 dark:ring-white/10">
          
          {/* OS Window Bar */}
          <div className="flex items-center justify-between border-b border-slate-200/90 bg-slate-100/90 px-4 py-2.5 sm:px-6 dark:border-white/10 dark:bg-[#0b1017] text-xs">
            <div className="flex items-center gap-2">
              <span className="size-3 rounded-full bg-[#ff5f56] inline-block border border-black/10" />
              <span className="size-3 rounded-full bg-[#ffbd2e] inline-block border border-black/10" />
              <span className="size-3 rounded-full bg-[#27c93f] inline-block border border-black/10" />
            </div>

            <div className="flex-1 max-w-xl mx-4 hidden md:flex items-center gap-2 rounded-lg border border-slate-200 bg-white/90 px-3 py-1 text-[11px] font-mono text-slate-600 shadow-2xs dark:border-white/10 dark:bg-white/5 dark:text-white/70">
              <Lock className="size-3 text-emerald-600 dark:text-emerald-400 shrink-0" />
              <span className="truncate">https://app.geolyse.site/projects/thws-wuerzburg/copilot</span>
              <RotateCw className="size-3 text-slate-400 ml-auto shrink-0 opacity-60" />
            </div>

            <div className="flex items-center gap-3">
              <div className="flex items-center gap-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-600 dark:text-emerald-400">
                <span className="size-1.5 rounded-full bg-emerald-500 animate-ping" />
                <span>GEObot AI Online</span>
              </div>
            </div>
          </div>

          {/* Two-Column App Layout (Sidebar + Active Chat) */}
          <div className="grid grid-cols-1 md:grid-cols-12 min-h-[640px]">
            
            {/* Left Sidebar: Real Scenario Switcher */}
            <aside className="md:col-span-4 lg:col-span-3 border-b md:border-b-0 md:border-r border-slate-200/80 bg-slate-50/80 p-4 dark:border-white/10 dark:bg-[#090e15]/80 flex flex-col justify-between">
              <div>
                
                {/* Project Context Card */}
                <div className="rounded-xl border border-slate-200/80 bg-white p-3 shadow-2xs dark:border-white/10 dark:bg-white/5 mb-4">
                  <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400 dark:text-white/40 mb-1">
                    {isDe ? "Aktives Projekt" : "Active Project"}
                  </div>
                  <div className="flex items-center justify-between">
                    <div className="font-bold text-xs sm:text-sm text-slate-900 dark:text-white truncate">
                      THWS Würzburg
                    </div>
                    <span className="rounded-md bg-emerald-500/10 px-1.5 py-0.5 text-[10px] font-mono font-bold text-emerald-600 dark:text-emerald-400 border border-emerald-500/20">
                      GEO: 78
                    </span>
                  </div>
                </div>

                {/* Scenario Switcher List */}
                <div className="space-y-1.5">
                  <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400 dark:text-white/40 px-2 py-1 flex items-center justify-between">
                    <span>{isDe ? "GEObot Chats (Klicken)" : "GEObot Chats (Click)"}</span>
                    <MessageSquare className="size-3" />
                  </div>

                  {SCENARIOS.map((scenario) => {
                    const isActive = scenario.id === activeScenarioId;
                    const IconComp = scenario.icon;
                    return (
                      <button
                        key={scenario.id}
                        type="button"
                        onClick={() => setActiveScenarioId(scenario.id)}
                        className={cn(
                          "w-full text-left p-2.5 rounded-xl text-xs transition-all flex flex-col gap-1 cursor-pointer border",
                          isActive
                            ? "bg-[#f45d12]/15 text-[#f45d12] font-bold border-[#f45d12]/30 shadow-xs dark:bg-[#f45d12]/20"
                            : "border-transparent text-slate-600 hover:bg-slate-200/60 hover:text-slate-900 dark:text-white/70 dark:hover:bg-white/5 dark:hover:text-white",
                        )}
                      >
                        <div className="flex items-center justify-between w-full">
                          <div className="flex items-center gap-2 truncate">
                            <IconComp className={cn("size-3.5 shrink-0", isActive ? "text-[#f45d12]" : "text-slate-400")} />
                            <span className="truncate">{isDe ? scenario.titleDe : scenario.titleEn}</span>
                          </div>
                          {isActive && <ChevronRight className="size-3.5 shrink-0 text-[#f45d12]" />}
                        </div>
                        <span className="text-[10px] text-slate-400 dark:text-white/40 font-mono pl-5.5">
                          {isDe ? scenario.badgeDe : scenario.badgeEn}
                        </span>
                      </button>
                    );
                  })}
                </div>

              </div>

              {/* Bottom Telemetry */}
              <div className="mt-4 pt-3 border-t border-slate-200/80 dark:border-white/10 text-[11px] text-slate-500 dark:text-white/50 space-y-1">
                <div className="flex items-center gap-1.5 font-mono">
                  <Database className="size-3 text-[#f45d12]" />
                  <span>RAG Context: Hochschul-SPO</span>
                </div>
                <div className="flex items-center gap-1.5 font-mono">
                  <ShieldCheck className="size-3 text-emerald-500" />
                  <span>LLM: GPT-4o / GEOlyse Engine</span>
                </div>
              </div>
            </aside>

            {/* Right Chat Area: REAL GEObot Response Styling */}
            <main className="md:col-span-8 lg:col-span-9 p-4 sm:p-6 lg:p-7 flex flex-col justify-between space-y-6">
              
              {/* Authentic In-App GEObot Header */}
              <div className="flex items-center justify-between border-b border-slate-200/80 pb-3 dark:border-white/10">
                <div className="flex items-center gap-2.5">
                  <div className="flex items-center gap-1.5 font-bold text-sm text-slate-900 dark:text-white">
                    <Sparkles className="size-4 text-[#f45d12]" />
                    <span>GEObot</span>
                    <span className="rounded bg-[#f45d12] px-1.5 py-0.2 text-[10px] font-bold text-white">
                      AI
                    </span>
                  </div>

                  <span className="inline-flex items-center gap-1 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2 py-0.5 text-[10px] font-semibold text-emerald-600 dark:text-emerald-400">
                    <span className="size-1.5 rounded-full bg-emerald-500" />
                    {isDe ? currentScenario.badgeDe : currentScenario.badgeEn}
                  </span>
                </div>

                <div className="flex items-center gap-2">
                  <span className="text-[10px] font-mono text-slate-500 dark:text-white/50 bg-slate-100 dark:bg-white/10 px-2 py-0.5 rounded">
                    {isDe ? "AKTUELLER BEREICH: Dashboard" : "CURRENT SCOPE: Dashboard"}
                  </span>
                </div>
              </div>

              {/* Message Feed */}
              <div className="space-y-6">
                
                {/* User Prompt */}
                <div className="flex items-start gap-3 justify-end max-w-2xl ml-auto">
                  <div className="rounded-2xl rounded-tr-xs bg-slate-900 text-white dark:bg-[#f45d12] dark:text-white px-4 py-3 text-xs sm:text-sm font-medium shadow-md">
                    <p className="leading-relaxed">
                      {isDe ? currentScenario.userPromptDe : currentScenario.userPromptEn}
                    </p>
                    <div className="mt-1 text-[10px] text-white/60 text-right font-mono">
                      {isDe ? "Heute, 14:28 Uhr · Campus Admin" : "Today, 2:28 PM · Campus Admin"}
                    </div>
                  </div>
                  <div className="flex size-8 shrink-0 items-center justify-center rounded-full bg-slate-200 text-slate-800 dark:bg-white/15 dark:text-white font-bold text-xs">
                    <User className="size-4" />
                  </div>
                </div>

                {/* GEObot Response: Authentic In-App Formatting */}
                <div className="flex items-start gap-3 max-w-3xl">
                  <div className="flex size-8 shrink-0 items-center justify-center rounded-full bg-[#f45d12]/15 text-[#f45d12] border border-[#f45d12]/30 shadow-xs">
                    <Bot className="size-4.5" />
                  </div>

                  <div className="flex-1 rounded-2xl rounded-tl-xs border border-slate-200/90 bg-slate-50/90 text-slate-800 dark:border-white/10 dark:bg-[#0c1118]/90 dark:text-white/90 p-4 sm:p-5 shadow-sm space-y-4">
                    
                    {/* Response Steps Body */}
                    <div className="text-xs sm:text-sm text-slate-700 dark:text-white/80 space-y-3 leading-relaxed">
                      <p className="font-medium text-slate-900 dark:text-white">
                        {steps.intro}
                      </p>

                      <div className="space-y-1.5 pl-1">
                        <p className="font-bold text-slate-900 dark:text-white">{steps.step1Title}</p>
                        <ul className="list-disc list-inside space-y-1 pl-2 text-slate-600 dark:text-white/70">
                          {steps.step1Bullets.map((bullet, i) => (
                            <li key={i}>{bullet}</li>
                          ))}
                        </ul>
                      </div>

                      <div className="space-y-1.5 pl-1">
                        <p className="font-bold text-slate-900 dark:text-white">{steps.step2Title}</p>
                        <ul className="list-disc list-inside space-y-1 pl-2 text-slate-600 dark:text-white/70">
                          {steps.step2Bullets.map((bullet, i) => (
                            <li key={i}>{bullet}</li>
                          ))}
                        </ul>
                      </div>

                      <div className="space-y-1.5 pl-1">
                        <p className="font-bold text-slate-900 dark:text-white">{steps.step3Title}</p>
                        <ul className="list-disc list-inside space-y-1 pl-2 text-slate-600 dark:text-white/70">
                          {steps.step3Bullets.map((bullet, i) => (
                            <li key={i}>{bullet}</li>
                          ))}
                        </ul>
                      </div>

                      <p className="text-[11px] text-slate-500 dark:text-white/50 italic border-l-2 border-[#f45d12] pl-2.5 py-0.5">
                        {steps.note}
                      </p>
                    </div>

                    {/* Sources (QUELLEN) like real app */}
                    <div className="border-t border-slate-200/60 dark:border-white/10 pt-3">
                      <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400 dark:text-white/40 mb-2 flex items-center gap-1.5">
                        <BookOpen className="size-3 text-[#f45d12]" />
                        <span>QUELLEN ({currentScenario.sources.length}):</span>
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {currentScenario.sources.map((src, i) => (
                          <div
                            key={i}
                            className="inline-flex items-center gap-1.5 rounded-full border border-blue-500/20 bg-blue-500/5 px-3 py-1 text-[11px] text-blue-600 dark:text-blue-400 font-medium hover:bg-blue-500/10 transition-colors"
                          >
                            <span>{isDe ? src.titleDe : src.titleEn}</span>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Quick Actions (SCHNELLAKTIONEN) like real app */}
                    <div className="border-t border-slate-200/60 dark:border-white/10 pt-3">
                      <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400 dark:text-white/40 mb-2 flex items-center gap-1.5">
                        <ZapIcon className="size-3 text-amber-500" />
                        <span>SCHNELLAKTIONEN:</span>
                      </div>
                      <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                        {currentScenario.quickActions.map((action, i) => (
                          <a
                            key={i}
                            href={action.href || "#dashboard"}
                            className="flex items-center justify-between rounded-xl border border-slate-200/80 bg-white p-2.5 text-xs font-semibold text-slate-800 hover:border-[#f45d12] hover:text-[#f45d12] dark:border-white/10 dark:bg-white/5 dark:text-white dark:hover:border-[#f45d12] transition-all shadow-2xs group"
                          >
                            <span className="truncate">{isDe ? action.titleDe : action.titleEn}</span>
                            <ArrowUpRight className="size-3.5 text-slate-400 group-hover:text-[#f45d12] transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
                          </a>
                        ))}
                      </div>
                    </div>

                    {/* Suggested Follow-ups (VORGESCHLAGENE FOLGEFRAGEN) */}
                    <div className="border-t border-slate-200/60 dark:border-white/10 pt-3">
                      <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400 dark:text-white/40 mb-2">
                        {isDe ? "VORGESCHLAGENE FOLGEFRAGEN:" : "SUGGESTED FOLLOW-UPS:"}
                      </div>
                      <div className="flex flex-wrap gap-2">
                        {(isDe ? currentScenario.suggestedFollowUpsDe : currentScenario.suggestedFollowUpsEn).map(
                          (prompt, i) => (
                            <button
                              key={i}
                              type="button"
                              className="inline-flex items-center gap-1.5 rounded-full border border-slate-200/80 bg-white/80 px-3 py-1 text-xs text-slate-600 hover:border-[#f45d12]/50 hover:text-[#f45d12] dark:border-white/10 dark:bg-white/5 dark:text-white/70 dark:hover:border-[#f45d12] transition-all cursor-pointer shadow-2xs"
                            >
                              <span>{prompt}</span>
                              <ChevronRight className="size-3 opacity-60" />
                            </button>
                          )
                        )}
                      </div>
                    </div>

                  </div>
                </div>

              </div>

              {/* In-App Composer Bar */}
              <div className="rounded-xl border border-slate-200/90 bg-white p-2 sm:p-2.5 dark:border-white/15 dark:bg-[#090d13] shadow-xs flex items-center gap-2">
                <input
                  type="text"
                  readOnly
                  placeholder={
                    isDe
                      ? "Fragen Sie GEObot nach GEOlyse oder diesem Projekt..."
                      : "Ask GEObot about GEOlyse or this project..."
                  }
                  className="flex-1 bg-transparent px-3 py-1.5 text-xs sm:text-sm text-slate-800 dark:text-white placeholder:text-slate-400 dark:placeholder:text-white/40 focus:outline-hidden"
                />
                
                <span className="hidden sm:inline-flex items-center gap-1 text-[10px] font-mono text-slate-400 dark:text-white/40">
                  {isDe ? "Shift+Enter für neue Zeile" : "Shift+Enter for newline"}
                </span>

                <Button
                  asChild
                  size="sm"
                  className="bg-[#f45d12] hover:bg-[#e0520d] text-white px-3.5 py-1.5 rounded-lg text-xs font-bold gap-1.5 shadow-xs cursor-pointer shrink-0"
                >
                  <Link href={`/${locale}/auth/login`}>
                    <span>{isDe ? "Fragen" : "Send"}</span>
                    <Send className="size-3" />
                  </Link>
                </Button>
              </div>

            </main>
          </div>

        </div>

        {/* 2. REAL INTERACTIVE DEMO: "DASHBOARD ANPASSEN" PLAYGROUND */}
        {false && (
        <div aria-hidden="true" className="hidden">
          
          <div className="text-center max-w-3xl mx-auto mb-10">
            <div className="inline-flex items-center gap-2 rounded-full border border-slate-300/80 bg-white/90 px-4 py-1.5 text-xs font-bold text-[#f45d12] shadow-xs mb-3 dark:border-white/15 dark:bg-white/5">
              <SlidersHorizontal className="size-4 text-[#f45d12]" />
              <span>{isDe ? "Live Interaktive Demo" : "Live Interactive Demo"}</span>
            </div>

            <h3 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white">
              {isDe
                ? "GEOlyse Dashboard anpassen: Probieren Sie es hier live aus"
                : "Customize Your GEOlyse Dashboard: Try It Live Here"}
            </h3>

            <p className="mt-3 text-base text-slate-600 dark:text-white/70 leading-relaxed">
              {isDe
                ? "Testen Sie den echten Drag-&-Drop-Bearbeitungsmodus direkt im Browser: Verschieben Sie Widgets, passen Sie Spaltenbreiten an oder tauschen Sie die Reihenfolge per Klick."
                : "Test the real drag-and-drop customization mode right in your browser: drag widgets, toggle column widths, and rearrange the layout with instant feedback."}
            </p>
          </div>

          {/* Bounded Interactive Dashboard Box */}
          <div className="rounded-2xl sm:rounded-3xl border-2 border-slate-300/90 bg-white/90 dark:border-white/15 dark:bg-[#070b10] p-4 sm:p-6 lg:p-8 shadow-2xl relative transition-all">
            
            {/* Interactive Control Toolbar */}
            <div className="flex flex-wrap items-center justify-between gap-4 pb-5 mb-6 border-b border-slate-200/80 dark:border-white/10">
              
              <div className="flex flex-wrap items-center gap-3">
                <button
                  type="button"
                  onClick={() => setIsEditMode(!isEditMode)}
                  className={cn(
                    "inline-flex items-center gap-2 px-4 py-2 rounded-xl text-xs sm:text-sm font-bold transition-all cursor-pointer shadow-sm",
                    isEditMode
                      ? "bg-[#f45d12] text-white shadow-[#f45d12]/30 hover:bg-[#e0520d]"
                      : "bg-slate-100 hover:bg-slate-200 text-slate-800 dark:bg-white/10 dark:text-white dark:hover:bg-white/15"
                  )}
                >
                  <SlidersHorizontal className="size-4" />
                  <span>
                    {isEditMode
                      ? (isDe ? "Bearbeitungsmodus Aktiv" : "Edit Mode Active")
                      : (isDe ? "Dashboard anpassen" : "Customize Dashboard")}
                  </span>
                </button>

                {/* Quick Presets */}
                {isEditMode && (
                  <div className="hidden sm:flex items-center gap-1 bg-slate-100 dark:bg-white/5 p-1 rounded-xl border border-slate-200/80 dark:border-white/10 text-xs">
                    <span className="text-[10px] font-mono uppercase text-slate-400 dark:text-white/40 px-2">
                      {isDe ? "Raster:" : "Grid:"}
                    </span>
                    <button
                      type="button"
                      onClick={() => setAllSizes("sm")}
                      className="px-2.5 py-1 rounded-lg font-medium text-slate-600 hover:text-slate-900 dark:text-white/70 dark:hover:text-white hover:bg-white dark:hover:bg-white/10 transition-all cursor-pointer"
                    >
                      {isDe ? "Alle Kompakt (S)" : "All Compact (S)"}
                    </button>
                    <button
                      type="button"
                      onClick={() => {
                        setWidgets((prev) =>
                          prev.map((w, idx) => ({ ...w, size: idx % 2 === 0 ? "sm" : "md" }))
                        );
                      }}
                      className="px-2.5 py-1 rounded-lg font-medium text-slate-600 hover:text-slate-900 dark:text-white/70 dark:hover:text-white hover:bg-white dark:hover:bg-white/10 transition-all cursor-pointer"
                    >
                      {isDe ? "Ausgewogen (S/M)" : "Balanced (S/M)"}
                    </button>
                    <button
                      type="button"
                      onClick={() => setAllSizes("lg")}
                      className="px-2.5 py-1 rounded-lg font-medium text-slate-600 hover:text-slate-900 dark:text-white/70 dark:hover:text-white hover:bg-white dark:hover:bg-white/10 transition-all cursor-pointer"
                    >
                      {isDe ? "Vollansicht (L)" : "Full View (L)"}
                    </button>
                  </div>
                )}

                <button
                  type="button"
                  onClick={handleResetLayout}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-semibold text-slate-600 hover:text-slate-900 dark:text-white/60 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-white/5 transition-colors cursor-pointer"
                >
                  <RotateCcw className="size-3.5" />
                  <span>{isDe ? "Zurücksetzen" : "Reset Layout"}</span>
                </button>
              </div>

              <div className="flex items-center gap-3">
                {isSaved ? (
                  <span className="inline-flex items-center gap-1.5 text-xs font-bold text-emerald-600 dark:text-emerald-400 bg-emerald-500/10 px-3 py-1 rounded-lg border border-emerald-500/20">
                    <Check className="size-3.5" />
                    {isDe ? "Layout gespeichert!" : "Layout saved!"}
                  </span>
                ) : (
                  <button
                    type="button"
                    onClick={handleSaveLayout}
                    className="inline-flex items-center gap-1.5 bg-slate-900 hover:bg-[#f45d12] text-white dark:bg-white dark:text-black dark:hover:bg-[#f45d12] dark:hover:text-white px-4 py-2 rounded-xl text-xs font-bold transition-all shadow-xs cursor-pointer"
                  >
                    <CheckCircle2 className="size-3.5" />
                    <span>{isDe ? "Layout speichern" : "Save Layout"}</span>
                  </button>
                )}
              </div>

            </div>

            {/* Instruction Banner with explicit size explanation */}
            <div className="mb-6 rounded-xl border border-amber-500/30 bg-amber-500/10 p-3.5 text-xs text-amber-800 dark:text-amber-300 flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2.5">
                <Move className="size-4 shrink-0 text-[#f45d12]" />
                <span>
                  {isDe
                    ? "Widgets frei anordnen & skalieren: Nutzen Sie Drag & Drop zum Tauschen oder die Tasten [- / S / M / L / +] für flexible Widget-Größen mit Live-Grafiken."
                    : "Freely rearrange & scale widgets: Use drag & drop to swap cards or the [- / S / M / L / +] buttons to dynamically resize widgets with live vector charts."}
                </span>
              </div>
              <div className="flex items-center gap-2 shrink-0">
                <span className="rounded-md bg-amber-500/20 px-2 py-0.5 text-[10px] font-mono font-bold">
                  S: 1x1 · M: 2x1 · L: 2x2
                </span>
              </div>
            </div>

            {/* Drag & Drop Bounded Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 sm:gap-6 items-start">
              {widgets.map((widget, index) => {
                const isFirst = index === 0;
                const isLast = index === widgets.length - 1;
                const isSpan2 = widget.size === "md" || widget.size === "lg";
                const isLg = widget.size === "lg";

                return (
                  <div
                    key={widget.id}
                    draggable={isEditMode}
                    onDragStart={(e) => handleDragStart(e, widget.id)}
                    onDragOver={handleDragOver}
                    onDrop={(e) => handleDrop(e, widget.id)}
                    className={cn(
                      "rounded-2xl border bg-white p-5 shadow-sm transition-all relative dark:bg-[#0c1117] flex flex-col justify-between group/card",
                      isSpan2 ? "md:col-span-2" : "md:col-span-1",
                      isLg ? "min-h-[420px]" : "min-h-[290px]",
                      isEditMode
                        ? "border-dashed border-[#f45d12]/50 hover:border-[#f45d12] cursor-grab active:cursor-grabbing hover:shadow-md"
                        : "border-slate-200/90 dark:border-white/10",
                      draggedId === widget.id && "opacity-40 scale-95 border-[#f45d12]"
                    )}
                  >
                    {/* Widget Top Bar & Sizing / Reordering Controls */}
                    <div className="flex flex-wrap items-center justify-between border-b border-slate-100 dark:border-white/10 pb-3 mb-4 gap-2">
                      
                      <div className="flex items-center gap-2">
                        {isEditMode && (
                          <GripVertical className="size-4 text-slate-400 dark:text-white/40 cursor-grab shrink-0" />
                        )}
                        <div>
                          <div className="text-[10px] font-mono uppercase text-slate-400 dark:text-white/40 flex items-center gap-1.5">
                            <span>{isDe ? widget.categoryDe : widget.categoryEn}</span>
                            <span className="rounded bg-slate-100 dark:bg-white/10 px-1.5 py-0.2 text-[9px] font-bold text-slate-600 dark:text-white/70">
                              {widget.size.toUpperCase()}
                            </span>
                          </div>
                          <h4 className="text-xs sm:text-sm font-bold text-slate-900 dark:text-white">
                            {isDe ? widget.titleDe : widget.titleEn}
                          </h4>
                        </div>
                      </div>

                      {/* Controls: Reorder + Direct Size Stepper / Selector */}
                      {isEditMode && (
                        <div className="flex items-center gap-1.5">
                          {/* Reorder Buttons */}
                          <div className="flex items-center bg-slate-100 dark:bg-white/10 rounded-lg p-0.5 border border-slate-200/80 dark:border-white/10">
                            <button
                              type="button"
                              disabled={isFirst}
                              onClick={() => moveWidget(widget.id, -1)}
                              className="p-1 rounded hover:bg-white dark:hover:bg-white/20 disabled:opacity-30 cursor-pointer transition-colors"
                              title={isDe ? "Nach oben / links schieben" : "Move up / left"}
                            >
                              <ChevronLeft className="size-3.5" />
                            </button>
                            <button
                              type="button"
                              disabled={isLast}
                              onClick={() => moveWidget(widget.id, 1)}
                              className="p-1 rounded hover:bg-white dark:hover:bg-white/20 disabled:opacity-30 cursor-pointer transition-colors"
                              title={isDe ? "Nach unten / rechts schieben" : "Move down / right"}
                            >
                              <ChevronRight className="size-3.5" />
                            </button>
                          </div>

                          {/* Explicit Size Selector: [-] S M L [+] */}
                          <div className="flex items-center bg-slate-100 dark:bg-white/10 rounded-lg p-0.5 border border-slate-200/80 dark:border-white/10">
                            <button
                              type="button"
                              disabled={widget.size === "sm"}
                              onClick={() => stepSize(widget.id, -1)}
                              className="size-6 flex items-center justify-center rounded hover:bg-white dark:hover:bg-white/20 disabled:opacity-30 cursor-pointer text-xs font-bold transition-colors"
                              title={isDe ? "Verkleinern (-)" : "Decrease size (-)"}
                            >
                              <Minus className="size-3" />
                            </button>

                            {(["sm", "md", "lg"] as const).map((s) => (
                              <button
                                key={s}
                                type="button"
                                onClick={() => setWidgetSize(widget.id, s)}
                                className={cn(
                                  "px-2 py-0.5 rounded text-[10px] font-bold font-mono transition-all cursor-pointer",
                                  widget.size === s
                                    ? "bg-[#f45d12] text-white shadow-xs"
                                    : "text-slate-500 hover:text-slate-900 dark:text-white/60 dark:hover:text-white"
                                )}
                                title={
                                  s === "sm"
                                    ? (isDe ? "Kompakt (1x1)" : "Compact (1x1)")
                                    : s === "md"
                                    ? (isDe ? "Breit (2x1)" : "Wide (2x1)")
                                    : (isDe ? "Erweitert (2x2)" : "Expanded (2x2)")
                                }
                              >
                                {s.toUpperCase()}
                              </button>
                            ))}

                            <button
                              type="button"
                              disabled={widget.size === "lg"}
                              onClick={() => stepSize(widget.id, 1)}
                              className="size-6 flex items-center justify-center rounded hover:bg-white dark:hover:bg-white/20 disabled:opacity-30 cursor-pointer text-xs font-bold transition-colors"
                              title={isDe ? "Vergrößern (+)" : "Increase size (+)"}
                            >
                              <Plus className="size-3" />
                            </button>
                          </div>
                        </div>
                      )}

                    </div>

                    {/* WIDGET 1: REAL SVG RADIAL GAUGE & SPARKLINE (GEO-Score) */}
                    {widget.id === "geo-score" && (
                      <div className="space-y-4">
                        <div className={cn("grid gap-4 items-center", isSpan2 ? "grid-cols-1 md:grid-cols-12" : "grid-cols-1")}>
                          
                          {/* Radial Gauge Arc */}
                          <div className={cn("flex flex-col items-center justify-center p-3 rounded-xl bg-slate-50 dark:bg-white/5", isSpan2 ? "md:col-span-5" : "w-full")}>
                            <div className="relative size-36 flex items-center justify-center">
                              <svg className="size-full -rotate-90 transform" viewBox="0 0 120 120">
                                <circle
                                  cx="60"
                                  cy="60"
                                  r="48"
                                  className="stroke-slate-200 dark:stroke-white/10"
                                  strokeWidth="10"
                                  fill="none"
                                  strokeDasharray="301.59"
                                  strokeDashoffset="75"
                                  strokeLinecap="round"
                                />
                                <circle
                                  cx="60"
                                  cy="60"
                                  r="48"
                                  stroke="url(#geoGaugeGradient)"
                                  strokeWidth="10"
                                  fill="none"
                                  strokeDasharray="301.59"
                                  strokeDashoffset="95"
                                  strokeLinecap="round"
                                  className="transition-all duration-700"
                                />
                                <defs>
                                  <linearGradient id="geoGaugeGradient" x1="0%" y1="0%" x2="100%" y2="100%">
                                    <stop offset="0%" stopColor="#f45d12" />
                                    <stop offset="60%" stopColor="#f59e0b" />
                                    <stop offset="100%" stopColor="#10b981" />
                                  </linearGradient>
                                </defs>
                              </svg>
                              <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
                                <span className="text-3xl font-black text-slate-900 dark:text-white tracking-tight leading-none">
                                  78
                                </span>
                                <span className="text-[10px] font-mono text-slate-400 dark:text-white/50 mt-0.5">
                                  / 100
                                </span>
                                <span className="mt-1 rounded-full bg-emerald-500/10 px-2 py-0.2 text-[9px] font-bold text-emerald-600 dark:text-emerald-400 border border-emerald-500/20">
                                  Exzellent
                                </span>
                              </div>
                            </div>

                            <div className="mt-2 text-center">
                              <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400 inline-flex items-center gap-1">
                                <TrendingUp className="size-3" />
                                <span>+4.2% {isDe ? "im Monatsvergleich" : "vs last month"}</span>
                              </span>
                            </div>
                          </div>

                          {/* Historical Sparkline & Breakdown */}
                          <div className={cn("space-y-3", isSpan2 ? "md:col-span-7" : "w-full")}>
                            <div>
                              <div className="flex items-center justify-between text-[11px] font-mono mb-1 text-slate-500 dark:text-white/60">
                                <span>{isDe ? "6-Monats-Trendkurve" : "6-Month Trend Curve"}</span>
                                <span className="text-slate-400">62 → 78 Pkt.</span>
                              </div>
                              
                              {/* Real SVG Area Sparkline */}
                              <div className="h-16 w-full rounded-xl bg-slate-50 p-2 dark:bg-white/5 border border-slate-200/60 dark:border-white/10">
                                <svg className="size-full overflow-visible" viewBox="0 0 240 48" preserveAspectRatio="none">
                                  <defs>
                                    <linearGradient id="scoreAreaGrad" x1="0" y1="0" x2="0" y2="1">
                                      <stop offset="0%" stopColor="#f45d12" stopOpacity="0.3" />
                                      <stop offset="100%" stopColor="#f45d12" stopOpacity="0.0" />
                                    </linearGradient>
                                  </defs>
                                  {/* Area Fill */}
                                  <path
                                    d="M 5,42 Q 45,36 90,30 T 170,18 T 235,6 L 235,45 L 5,45 Z"
                                    fill="url(#scoreAreaGrad)"
                                  />
                                  {/* Stroke Line */}
                                  <path
                                    d="M 5,42 Q 45,36 90,30 T 170,18 T 235,6"
                                    fill="none"
                                    stroke="#f45d12"
                                    strokeWidth="2.5"
                                    strokeLinecap="round"
                                  />
                                  {/* Milestone dots */}
                                  <circle cx="5" cy="42" r="3" fill="#f45d12" />
                                  <circle cx="90" cy="30" r="3" fill="#f45d12" />
                                  <circle cx="170" cy="18" r="3" fill="#f59e0b" />
                                  <circle cx="235" cy="6" r="4" fill="#10b981" className="animate-pulse" />
                                </svg>
                              </div>
                            </div>

                            {/* Sub-dimension bars */}
                            <div className="space-y-1.5 pt-1">
                              <div className="flex justify-between text-[11px] font-medium">
                                <span className="text-slate-600 dark:text-white/70">Prompt-Recall:</span>
                                <span className="font-mono font-bold text-slate-900 dark:text-white">84%</span>
                              </div>
                              <div className="h-1.5 w-full bg-slate-100 dark:bg-white/10 rounded-full overflow-hidden">
                                <div className="h-full bg-blue-500 rounded-full w-[84%]" />
                              </div>

                              <div className="flex justify-between text-[11px] font-medium">
                                <span className="text-slate-600 dark:text-white/70">Schema.org JSON-LD:</span>
                                <span className="font-mono font-bold text-slate-900 dark:text-white">92%</span>
                              </div>
                              <div className="h-1.5 w-full bg-slate-100 dark:bg-white/10 rounded-full overflow-hidden">
                                <div className="h-full bg-amber-500 rounded-full w-[92%]" />
                              </div>

                              <div className="flex justify-between text-[11px] font-medium">
                                <span className="text-slate-600 dark:text-white/70">RAG Faktenkonsistenz:</span>
                                <span className="font-mono font-bold text-slate-900 dark:text-white">96%</span>
                              </div>
                              <div className="h-1.5 w-full bg-slate-100 dark:bg-white/10 rounded-full overflow-hidden">
                                <div className="h-full bg-emerald-500 rounded-full w-[96%]" />
                              </div>
                            </div>
                          </div>

                        </div>

                        {/* Extra Telemetry when L (Expanded) */}
                        {isLg && (
                          <div className="border-t border-slate-200/60 dark:border-white/10 pt-3 text-xs">
                            <div className="text-[10px] font-mono uppercase text-slate-400 dark:text-white/40 mb-2">
                              {isDe ? "Historische Audit-Protokolle:" : "Historical Audit Logs:"}
                            </div>
                            <div className="grid grid-cols-1 sm:grid-cols-3 gap-2 text-[11px] font-mono">
                              <div className="p-2 rounded-lg bg-slate-50 dark:bg-white/5 border border-slate-200/60 dark:border-white/10">
                                <div className="text-slate-400">06. Sep 2026 (Aktuell)</div>
                                <div className="font-bold text-slate-900 dark:text-white">78.0 Pkt. (+1.2)</div>
                                <div className="text-emerald-600 text-[10px]">142 URLs auditiert</div>
                              </div>
                              <div className="p-2 rounded-lg bg-slate-50 dark:bg-white/5 border border-slate-200/60 dark:border-white/10">
                                <div className="text-slate-400">15. Aug 2026</div>
                                <div className="font-bold text-slate-900 dark:text-white">76.8 Pkt. (+2.1)</div>
                                <div className="text-emerald-600 text-[10px]">138 URLs auditiert</div>
                              </div>
                              <div className="p-2 rounded-lg bg-slate-50 dark:bg-white/5 border border-slate-200/60 dark:border-white/10">
                                <div className="text-slate-400">01. Aug 2026</div>
                                <div className="font-bold text-slate-900 dark:text-white">74.7 Pkt. (+3.4)</div>
                                <div className="text-emerald-600 text-[10px]">132 URLs auditiert</div>
                              </div>
                            </div>
                          </div>
                        )}
                      </div>
                    )}

                    {/* WIDGET 2: REAL MULTI-ENGINE SVG AREA & LINE CHART (Zitations-Flow) */}
                    {widget.id === "citation-flow" && (
                      <div className="space-y-4">
                        {/* Real Multi-Series Chart */}
                        <div className="rounded-xl bg-slate-50 p-3 dark:bg-white/5 border border-slate-200/60 dark:border-white/10 space-y-2">
                          <div className="flex flex-wrap items-center justify-between text-[11px] font-mono text-slate-500 dark:text-white/60">
                            <div className="flex items-center gap-3">
                              <span className="inline-flex items-center gap-1 text-emerald-600 dark:text-emerald-400 font-bold">
                                <span className="size-2 rounded-full bg-emerald-500" /> Perplexity: 76%
                              </span>
                              <span className="inline-flex items-center gap-1 text-blue-600 dark:text-blue-400 font-bold">
                                <span className="size-2 rounded-full bg-blue-500" /> Gemini: 82%
                              </span>
                              <span className="inline-flex items-center gap-1 text-amber-600 dark:text-amber-400 font-bold">
                                <span className="size-2 rounded-full bg-amber-500" /> SearchGPT: 68%
                              </span>
                            </div>
                            <span className="text-[10px] text-slate-400">Mai – Okt 2026</span>
                          </div>

                          {/* Responsive SVG Chart */}
                          <div className="h-28 w-full">
                            <svg className="size-full overflow-visible" viewBox="0 0 460 110" preserveAspectRatio="none">
                              <defs>
                                <linearGradient id="perpGrad" x1="0" y1="0" x2="0" y2="1">
                                  <stop offset="0%" stopColor="#10b981" stopOpacity="0.25" />
                                  <stop offset="100%" stopColor="#10b981" stopOpacity="0.0" />
                                </linearGradient>
                              </defs>
                              
                              {/* Horizontal Grid lines */}
                              <line x1="20" y1="20" x2="450" y2="20" stroke="currentColor" strokeDasharray="3 3" className="text-slate-200 dark:text-white/10" />
                              <line x1="20" y1="50" x2="450" y2="50" stroke="currentColor" strokeDasharray="3 3" className="text-slate-200 dark:text-white/10" />
                              <line x1="20" y1="80" x2="450" y2="80" stroke="currentColor" strokeDasharray="3 3" className="text-slate-200 dark:text-white/10" />
                              
                              {/* Y-Axis labels */}
                              <text x="5" y="24" className="text-[9px] fill-slate-400 font-mono">80%</text>
                              <text x="5" y="54" className="text-[9px] fill-slate-400 font-mono">60%</text>
                              <text x="5" y="84" className="text-[9px] fill-slate-400 font-mono">40%</text>

                              {/* Perplexity Area Fill */}
                              <path
                                d="M 25,72 C 90,62 160,50 240,40 C 320,32 390,27 445,24 L 445,95 L 25,95 Z"
                                fill="url(#perpGrad)"
                              />

                              {/* Curve 1: Gemini (Blue) */}
                              <path
                                d="M 25,60 C 95,50 165,38 245,28 C 325,20 395,16 445,14"
                                fill="none"
                                stroke="#3b82f6"
                                strokeWidth="2.5"
                                strokeLinecap="round"
                              />

                              {/* Curve 2: Perplexity (Emerald) */}
                              <path
                                d="M 25,72 C 90,62 160,50 240,40 C 320,32 390,27 445,24"
                                fill="none"
                                stroke="#10b981"
                                strokeWidth="2.5"
                                strokeLinecap="round"
                              />

                              {/* Curve 3: SearchGPT (Amber) */}
                              <path
                                d="M 25,86 C 90,78 160,68 240,56 C 320,46 390,38 445,32"
                                fill="none"
                                stroke="#f59e0b"
                                strokeWidth="2"
                                strokeLinecap="round"
                              />

                              {/* Glowing Active Points */}
                              <circle cx="445" cy="14" r="4" fill="#3b82f6" />
                              <circle cx="445" cy="24" r="4" fill="#10b981" className="animate-pulse" />
                              <circle cx="445" cy="32" r="4" fill="#f59e0b" />
                            </svg>
                          </div>
                        </div>

                        {/* Extra Intent Breakdown when M or L */}
                        {isSpan2 && (
                          <div className="grid grid-cols-1 sm:grid-cols-3 gap-2.5 text-xs">
                            <div className="rounded-xl border border-slate-200/60 bg-slate-50 p-2.5 dark:border-white/10 dark:bg-white/5">
                              <span className="text-[10px] text-slate-400 font-mono block">Curricula & Module:</span>
                              <span className="font-bold text-slate-900 dark:text-white text-sm">88% Zitation</span>
                              <span className="text-[10px] text-emerald-600 block mt-0.5">52 Campus Prompts</span>
                            </div>
                            <div className="rounded-xl border border-slate-200/60 bg-slate-50 p-2.5 dark:border-white/10 dark:bg-white/5">
                              <span className="text-[10px] text-slate-400 font-mono block">Zulassung & NC:</span>
                              <span className="font-bold text-slate-900 dark:text-white text-sm">81% Zitation</span>
                              <span className="text-[10px] text-emerald-600 block mt-0.5">38 Campus Prompts</span>
                            </div>
                            <div className="rounded-xl border border-slate-200/60 bg-slate-50 p-2.5 dark:border-white/10 dark:bg-white/5">
                              <span className="text-[10px] text-slate-400 font-mono block">Forschung & Labore:</span>
                              <span className="font-bold text-slate-900 dark:text-white text-sm">71% Zitation</span>
                              <span className="text-[10px] text-emerald-600 block mt-0.5">24 Campus Prompts</span>
                            </div>
                          </div>
                        )}
                      </div>
                    )}

                    {/* WIDGET 3: REAL SVG DONUT & DOCUMENT EXTRACTION MATRIX (PDF Intelligence) */}
                    {widget.id === "pdf-intelligence" && (
                      <div className="space-y-4">
                        <div className={cn("grid gap-4 items-center", isSpan2 ? "grid-cols-1 md:grid-cols-12" : "grid-cols-1")}>
                          
                          {/* Segmented Donut Chart */}
                          <div className={cn("flex flex-col items-center justify-center p-3 rounded-xl bg-slate-50 dark:bg-white/5", isSpan2 ? "md:col-span-5" : "w-full")}>
                            <div className="relative size-32 flex items-center justify-center">
                              <svg className="size-full -rotate-90 transform" viewBox="0 0 100 100">
                                {/* Segment 1: Informatik & KI (52%) */}
                                <circle
                                  cx="50"
                                  cy="50"
                                  r="38"
                                  stroke="#10b981"
                                  strokeWidth="12"
                                  fill="none"
                                  strokeDasharray="238.76"
                                  strokeDashoffset="114.6"
                                  strokeLinecap="round"
                                />
                                {/* Segment 2: Wirtschaft & Medien (33%) */}
                                <circle
                                  cx="50"
                                  cy="50"
                                  r="38"
                                  stroke="#3b82f6"
                                  strokeWidth="12"
                                  fill="none"
                                  strokeDasharray="238.76"
                                  strokeDashoffset="160.0"
                                  strokeLinecap="round"
                                />
                                {/* Segment 3: Gestaltung (15%) */}
                                <circle
                                  cx="50"
                                  cy="50"
                                  r="38"
                                  stroke="#8b5cf6"
                                  strokeWidth="12"
                                  fill="none"
                                  strokeDasharray="238.76"
                                  strokeDashoffset="203.0"
                                  strokeLinecap="round"
                                />
                              </svg>
                              <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
                                <span className="text-2xl font-black text-slate-900 dark:text-white">18</span>
                                <span className="text-[9px] font-mono text-slate-400">PDF-SPOs</span>
                              </div>
                            </div>

                            <div className="flex items-center gap-2 mt-2 text-[10px] font-mono">
                              <span className="flex items-center gap-1 text-emerald-600"><span className="size-1.5 rounded-full bg-emerald-500" /> KI/Tech</span>
                              <span className="flex items-center gap-1 text-blue-600"><span className="size-1.5 rounded-full bg-blue-500" /> Wirt.</span>
                              <span className="flex items-center gap-1 text-purple-600"><span className="size-1.5 rounded-full bg-purple-500" /> Gest.</span>
                            </div>
                          </div>

                          {/* Extraction Health Telemetry */}
                          <div className={cn("space-y-2.5", isSpan2 ? "md:col-span-7" : "w-full")}>
                            <div className="rounded-xl border border-slate-200/70 bg-slate-50 p-3 dark:border-white/10 dark:bg-white/5 space-y-2 text-xs">
                              <div className="flex justify-between items-center text-emerald-600 dark:text-emerald-400 font-semibold">
                                <span className="flex items-center gap-1.5">
                                  <CheckCircle2 className="size-3.5" />
                                  <span>420 ECTS-Module extrahiert</span>
                                </span>
                                <span className="font-mono font-bold">100% OK</span>
                              </div>
                              <div className="flex justify-between items-center text-blue-600 dark:text-blue-400 font-semibold">
                                <span className="flex items-center gap-1.5">
                                  <FileText className="size-3.5" />
                                  <span>Schema.org Validiert</span>
                                </span>
                                <span className="font-mono font-bold">JSON-LD</span>
                              </div>
                              <div className="flex justify-between items-center text-slate-600 dark:text-white/70">
                                <span>Halluzinationsrisiko:</span>
                                <span className="font-mono font-bold text-emerald-600">0.0% (Grounded)</span>
                              </div>
                            </div>
                          </div>

                        </div>

                        {/* Extra Documents when L */}
                        {isLg && (
                          <div className="border-t border-slate-200/60 dark:border-white/10 pt-3 text-xs space-y-1.5">
                            <div className="text-[10px] font-mono uppercase text-slate-400 dark:text-white/40">
                              {isDe ? "Indizierte Modulhandbücher (Auszug):" : "Indexed Course Handbooks (Sample):"}
                            </div>
                            <div className="space-y-1 text-[11px] font-mono">
                              <div className="flex justify-between p-2 rounded-lg bg-slate-50 dark:bg-white/5">
                                <span>Modulhandbuch_BSc_Informatik_SPO2025.pdf</span>
                                <span className="text-emerald-600 font-bold">64 S. · 100% konsistent</span>
                              </div>
                              <div className="flex justify-between p-2 rounded-lg bg-slate-50 dark:bg-white/5">
                                <span>SPO_Master_Artificial_Intelligence_2026.pdf</span>
                                <span className="text-emerald-600 font-bold">38 S. · 100% konsistent</span>
                              </div>
                            </div>
                          </div>
                        )}
                      </div>
                    )}

                    {/* WIDGET 4: REAL HORIZONTAL BENCHMARK COMPARISON BARS (Rangliste) */}
                    {widget.id === "benchmark-leaderboard" && (
                      <div className="space-y-4">
                        {/* Real SVG Horizontal Comparative Bars */}
                        <div className="space-y-3">
                          {/* Item 1: THWS */}
                          <div className="space-y-1">
                            <div className="flex items-center justify-between text-xs font-bold">
                              <span className="flex items-center gap-1.5 text-slate-900 dark:text-white">
                                <Award className="size-3.5 text-[#f45d12]" />
                                <span>1. THWS Würzburg-Schweinfurt</span>
                                <span className="rounded-sm bg-[#f45d12]/10 text-[#f45d12] px-1 py-0.2 text-[9px]">
                                  {isDe ? "Hauptcampus" : "Primary"}
                                </span>
                              </span>
                              <span className="font-mono text-[#f45d12]">78 / 100</span>
                            </div>
                            <div className="h-3 w-full bg-slate-100 dark:bg-white/10 rounded-full overflow-hidden p-0.5">
                              <div className="h-full bg-gradient-to-r from-[#f45d12] to-amber-500 rounded-full w-[78%] transition-all duration-700" />
                            </div>
                          </div>

                          {/* Item 2: TU München */}
                          <div className="space-y-1">
                            <div className="flex items-center justify-between text-xs font-medium">
                              <span className="text-slate-700 dark:text-white/80">2. TU München (Informatik)</span>
                              <span className="font-mono text-slate-600 dark:text-white/60">74 (-4 Pkt.)</span>
                            </div>
                            <div className="h-2.5 w-full bg-slate-100 dark:bg-white/10 rounded-full overflow-hidden">
                              <div className="h-full bg-blue-500 rounded-full w-[74%]" />
                            </div>
                          </div>

                          {/* Item 3: OTH Regensburg */}
                          <div className="space-y-1">
                            <div className="flex items-center justify-between text-xs font-medium">
                              <span className="text-slate-700 dark:text-white/80">3. OTH Regensburg</span>
                              <span className="font-mono text-slate-600 dark:text-white/60">62 (-16 Pkt.)</span>
                            </div>
                            <div className="h-2.5 w-full bg-slate-100 dark:bg-white/10 rounded-full overflow-hidden">
                              <div className="h-full bg-amber-500 rounded-full w-[62%]" />
                            </div>
                          </div>

                          {/* Item 4: FAU Erlangen */}
                          <div className="space-y-1">
                            <div className="flex items-center justify-between text-xs font-medium">
                              <span className="text-slate-700 dark:text-white/80">4. FAU Erlangen-Nürnberg</span>
                              <span className="font-mono text-slate-600 dark:text-white/60">59 (-19 Pkt.)</span>
                            </div>
                            <div className="h-2.5 w-full bg-slate-100 dark:bg-white/10 rounded-full overflow-hidden">
                              <div className="h-full bg-slate-400 dark:bg-white/30 rounded-full w-[59%]" />
                            </div>
                          </div>
                        </div>

                        {/* Extra Comparative Matrix when L */}
                        {isLg && (
                          <div className="border-t border-slate-200/60 dark:border-white/10 pt-3 text-xs">
                            <div className="text-[10px] font-mono uppercase text-slate-400 dark:text-white/40 mb-2">
                              {isDe ? "4-Dimensionen Direktvergleich (THWS vs. Ø Mitbewerber):" : "4-Dimension Direct Comparison (THWS vs. Peers):"}
                            </div>
                            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-[11px] font-mono">
                              <div className="p-2 rounded-lg bg-slate-50 dark:bg-white/5">
                                <span className="text-slate-400 block text-[10px]">Prompt-Recall:</span>
                                <span className="font-bold text-emerald-600">+14% Vorsprung</span>
                              </div>
                              <div className="p-2 rounded-lg bg-slate-50 dark:bg-white/5">
                                <span className="text-slate-400 block text-[10px]">Schema-Tiefe:</span>
                                <span className="font-bold text-emerald-600">+22% Vorsprung</span>
                              </div>
                              <div className="p-2 rounded-lg bg-slate-50 dark:bg-white/5">
                                <span className="text-slate-400 block text-[10px]">PDF-Klarheit:</span>
                                <span className="font-bold text-emerald-600">+18% Vorsprung</span>
                              </div>
                              <div className="p-2 rounded-lg bg-slate-50 dark:bg-white/5">
                                <span className="text-slate-400 block text-[10px]">Faktenkonsistenz:</span>
                                <span className="font-bold text-emerald-600">+12% Vorsprung</span>
                              </div>
                            </div>
                          </div>
                        )}
                      </div>
                    )}

                    {/* Bottom-right interactive resize grip handle */}
                    {isEditMode && (
                      <button
                        type="button"
                        onClick={() => cycleSize(widget.id)}
                        title={
                          isDe
                            ? `Größe ändern (Aktuell: ${widget.size.toUpperCase()} · Klicken zum Umschalten: S → M → L)`
                            : `Resize (Current: ${widget.size.toUpperCase()} · Click to cycle: S → M → L)`
                        }
                        className="absolute bottom-1.5 right-1.5 p-1 text-slate-400 hover:text-[#f45d12] dark:text-white/30 dark:hover:text-[#f45d12] transition-colors cursor-se-resize group/grip flex items-center gap-1 rounded"
                      >
                        <span className="text-[9px] font-mono font-bold opacity-0 group-hover/grip:opacity-100 transition-opacity uppercase text-[#f45d12]">
                          {widget.size}
                        </span>
                        <svg className="size-3.5 fill-current" viewBox="0 0 16 16">
                          <path d="M14 14H12V12H14V14ZM14 10H12V8H14V10ZM10 14H8V12H10V14ZM14 6H12V4H14V6ZM6 14H4V12H6V14ZM10 10H8V8H10V10Z" />
                        </svg>
                      </button>
                    )}

                  </div>
                );
              })}
            </div>

          </div>

          {/* Direct Workspace CTA */}
          <div className="mt-10 text-center">
            <Button
              asChild
              size="lg"
              className="gap-2.5 bg-[#f45d12] hover:bg-[#e0520d] text-white font-bold rounded-full px-8 py-3.5 shadow-xl shadow-[#f45d12]/30 transition-all hover:scale-105 cursor-pointer"
            >
              <Link href={`/${locale}/auth/login`}>
                <span>{isDe ? "Eigenes Dashboard im Workspace anpassen" : "Customize Your Dashboard in Workspace"}</span>
                <ArrowRight className="size-4" />
              </Link>
            </Button>
          </div>

        </div>
        )}

      </div>
    </section>
    <DashboardCustomizerSection locale={locale} isDe={isDe} />
    </>
  );
}

function ZapIcon(props: React.SVGProps<SVGSVGElement>) {
  return (
    <svg
      {...props}
      xmlns="http://www.w3.org/2000/svg"
      width="24"
      height="24"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" />
    </svg>
  );
}
