"use client";

import { useState } from "react";
import {
  Sparkles,
  Settings2,
  ShieldCheck,
  CheckCircle2,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface BentoProductFeaturesProps {
  isDe?: boolean;
}

export function BentoProductFeatures({ isDe = true }: BentoProductFeaturesProps) {
  const [isCrawlerActive, setIsCrawlerActive] = useState(true);

  return (
    <section id="features" className="py-24 sm:py-32 bg-[#f8fafc] text-slate-900 border-t border-slate-200/80 dark:bg-[#050709] dark:text-white dark:border-white/10 relative overflow-hidden transition-colors">
      {/* Subtle ambient lighting */}
      <div className="pointer-events-none absolute inset-0 -z-10 flex justify-center">
        <div className="h-[500px] w-[800px] rounded-full bg-[#f45d12]/5 blur-[160px]" />
      </div>

      <div className="container mx-auto px-4 sm:px-6 lg:px-8 max-w-6xl">
        {/* Section Header - Clean & Minimalist */}
        <div className="text-center max-w-2xl mx-auto mb-14 sm:mb-20">
          <h2 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-slate-900 dark:text-white">
            {isDe ? "Produktfunktionen" : "Product Features"}
          </h2>
          <p className="mt-4 text-base sm:text-lg text-slate-600 dark:text-white/60 leading-relaxed">
            {isDe
              ? "Erfassen, priorisieren und optimieren Sie die KI-Sichtbarkeit Ihrer Hochschule auf einer zentralen Plattform."
              : "Organize, prioritize, and track your campus AI visibility efficiently on a single platform."}
          </p>
        </div>

        {/* Bento Grid - Exact Structure from 21st.dev Screenshot */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 sm:gap-6 items-stretch">
          
          {/* Card 1: Left Tall Card (Spans 5 cols on lg, full height) */}
          <div className="lg:col-span-5 rounded-3xl border border-slate-200/80 bg-white/95 text-slate-900 shadow-xl transition-all hover:border-slate-300 dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white dark:hover:border-white/20 p-7 sm:p-9 flex flex-col justify-between">
            <div>
              {/* Green/Emerald Accent Icon Badge (Zapier-like style) */}
              <div className="size-12 rounded-2xl bg-emerald-50 border border-emerald-200 flex items-center justify-center text-emerald-600 dark:bg-emerald-500/15 dark:border-emerald-500/25 dark:text-emerald-400 mb-7 shadow-xs">
                <Sparkles className="size-6 text-emerald-600 dark:text-emerald-400" />
              </div>

              <h3 className="text-2xl font-bold tracking-tight text-slate-900 dark:text-white">
                {isDe ? "Autonomes Hochschul-Audit" : "Autonomous Campus Audit"}
              </h3>

              <p className="mt-4 text-sm sm:text-[15px] text-slate-600 dark:text-white/65 leading-relaxed">
                {isDe
                  ? "Asynchroner Deep-Crawl von Universitäts-Websites, Fakultäten und 80-seitigen PDF-Modulhandbüchern. Bereitet jeden Studiengang für modernste LLM-Synthese auf."
                  : "Unlock effortless campus intelligence. Asynchronously crawls university portals, faculty directories, and dense PDF curricula into machine-verifiable knowledge graphs."}
              </p>

              {/* Status Points */}
              <div className="mt-6 space-y-2.5 text-xs font-medium text-slate-700 dark:text-white/70">
                <div className="flex items-center gap-2.5">
                  <CheckCircle2 className="size-4 text-emerald-600 dark:text-emerald-400 shrink-0" />
                  <span>{isDe ? "Automatisierte Schema.org JSON-LD Wissensgraphen" : "Automated Schema.org JSON-LD entity graph"}</span>
                </div>
                <div className="flex items-center gap-2.5">
                  <CheckCircle2 className="size-4 text-emerald-600 dark:text-emerald-400 shrink-0" />
                  <span>{isDe ? "ECTS & Akkreditierungs-Extraktion" : "ECTS & modular accreditation extraction"}</span>
                </div>
                <div className="flex items-center gap-2.5">
                  <CheckCircle2 className="size-4 text-emerald-600 dark:text-emerald-400 shrink-0" />
                  <span>{isDe ? "Zero-Latency Ingestion für RAG-Pipelines" : "Zero-latency ingestion for RAG pipelines"}</span>
                </div>
              </div>
            </div>

            {/* Bottom Row: Configure button + interactive switch toggle */}
            <div className="mt-10 pt-6 border-t border-slate-100 dark:border-white/10 flex items-center justify-between">
              <button
                type="button"
                className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-4 py-2 text-xs font-medium text-slate-700 hover:bg-slate-100 hover:border-slate-300 dark:border-white/15 dark:bg-white/5 dark:text-white dark:hover:bg-white/10 dark:hover:border-white/25 transition-all cursor-pointer shadow-xs"
              >
                <Settings2 className="size-3.5 text-slate-600 dark:text-white/80" />
                <span>{isDe ? "Konfigurieren" : "Configure"}</span>
              </button>

              {/* Interactive Switch */}
              <button
                type="button"
                onClick={() => setIsCrawlerActive(!isCrawlerActive)}
                className={cn(
                  "relative inline-flex h-6 w-11 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-hidden",
                  isCrawlerActive ? "bg-emerald-500" : "bg-slate-200 dark:bg-white/20"
                )}
                aria-label="Toggle autonomous crawler"
              >
                <span
                  className={cn(
                    "pointer-events-none inline-block size-5 transform rounded-full bg-white shadow-sm ring-0 transition duration-200 ease-in-out",
                    isCrawlerActive ? "translate-x-5" : "translate-x-0"
                  )}
                />
              </button>
            </div>
          </div>

          {/* Right Section: 2x2 Grid + Bottom Wide Card (Spans 7 cols on lg) */}
          <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-5 sm:gap-6">
            
            {/* Card 2: Trackers Connected (Top Middle) */}
            <div className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-900 shadow-xl transition-all hover:border-slate-300 dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white dark:hover:border-white/20 p-6 sm:p-7 flex flex-col justify-between">
              <div>
                <h4 className="text-base font-bold text-slate-900 dark:text-white">
                  {isDe ? "Überwachte KI-Modelle" : "Trackers Connected"}
                </h4>
                <p className="text-xs text-slate-500 dark:text-white/50 mt-1 font-mono">
                  {isDe ? "Primär: Google Gemini · Multi-Modell Sync" : "Primary: Google Gemini · Multi-Engine Sync"}
                </p>
              </div>

              {/* Overlapping Engine Avatars */}
              <div className="mt-8 flex items-center justify-between">
                <div className="flex -space-x-2.5">
                  {/* Gemini (Primary Engine) */}
                  <div className="size-9 rounded-full bg-purple-50 border-2 border-purple-400 ring-2 ring-purple-400/30 flex items-center justify-center text-[10px] font-black text-purple-700 dark:bg-[#272338] dark:border-purple-400 dark:ring-purple-500/30 dark:text-purple-300 shadow-md z-10" title="Google Gemini (Primary)">
                    GM
                  </div>
                  {/* ChatGPT */}
                  <div className="size-9 rounded-full bg-emerald-50 border-2 border-white dark:border-[#0e1217] flex items-center justify-center text-[10px] font-bold text-emerald-700 dark:bg-[#1b3028] dark:text-emerald-400 shadow-sm" title="ChatGPT">
                    GPT
                  </div>
                  {/* Perplexity */}
                  <div className="size-9 rounded-full bg-cyan-50 border-2 border-white dark:border-[#0e1217] flex items-center justify-center text-[10px] font-bold text-cyan-700 dark:bg-[#1b2733] dark:text-cyan-400 shadow-sm" title="Perplexity">
                    PX
                  </div>
                  {/* Claude */}
                  <div className="size-9 rounded-full bg-amber-50 border-2 border-white dark:border-[#0e1217] flex items-center justify-center text-[10px] font-bold text-amber-700 dark:bg-[#35251b] dark:text-amber-400 shadow-sm" title="Claude">
                    CL
                  </div>
                </div>

                <span className="inline-flex items-center gap-1.5 text-[11px] font-mono font-semibold text-purple-700 bg-purple-50 border border-purple-200 dark:text-purple-300 dark:bg-purple-500/15 dark:border-purple-500/25 px-2.5 py-1 rounded-full">
                  <span className="size-1.5 rounded-full bg-purple-500 dark:bg-purple-400 animate-pulse" />
                  Gemini Core
                </span>
              </div>
            </div>

            {/* Card 3: 10X Stat (Top Right) */}
            <div className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-900 shadow-xl transition-all hover:border-slate-300 dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white dark:hover:border-white/20 p-6 sm:p-7 flex flex-col justify-center items-center text-center">
              <span className="text-6xl sm:text-7xl font-black tracking-tight text-slate-900 dark:text-white">
                10X
              </span>
              <p className="mt-2 text-xs font-mono uppercase tracking-wider text-slate-500 dark:text-white/50">
                {isDe ? "Zitationsgeschwindigkeit" : "Citation Velocity"}
              </p>
            </div>

            {/* Card 4: GEO Health Index (Middle Left) */}
            <div className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-900 shadow-xl transition-all hover:border-slate-300 dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white dark:hover:border-white/20 p-6 sm:p-7 flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between">
                  <h4 className="text-base font-bold text-slate-900 dark:text-white">
                    {isDe ? "GEO Health Index" : "GEO Health Index"}
                  </h4>
                  {/* Pill Badge */}
                  <span className="rounded-full border border-amber-400/60 bg-amber-50 text-amber-800 dark:border-amber-500/40 dark:bg-amber-500/10 dark:text-amber-400 px-2.5 py-0.5 text-[10px] font-mono font-medium">
                    {isDe ? "Top 5% Benchmark" : "Top 5% Benchmark"}
                  </span>
                </div>
                <p className="text-xs text-slate-500 dark:text-white/50 mt-0.5">
                  {isDe ? "Zitations-Analytik" : "Citation Analytics"}
                </p>
              </div>

              <div className="mt-6">
                <div className="flex items-baseline gap-2">
                  <span className="text-4xl sm:text-5xl font-black tracking-tight text-slate-900 dark:text-white">
                    89.4%
                  </span>
                </div>
                <div className="mt-2 flex items-center justify-between text-xs text-slate-500 dark:text-white/50 font-mono">
                  <span>{isDe ? "Autoritativer Zitationsgrad" : "Citation Authority Rate"}</span>
                  <span className="text-emerald-600 dark:text-emerald-400 font-bold">+18.2%</span>
                </div>
              </div>
            </div>

            {/* Card 5: Hallucination Defense (Middle Right) */}
            <div className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-900 shadow-xl transition-all hover:border-slate-300 dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white dark:hover:border-white/20 p-6 sm:p-7 flex flex-col justify-between">
              <div>
                <h4 className="text-base font-bold text-slate-900 dark:text-white">
                  {isDe ? "Halluzinationsschutz" : "Hallucination Defense"}
                </h4>
                <p className="mt-2 text-xs text-slate-600 dark:text-white/60 leading-relaxed">
                  {isDe
                    ? "Deterministische Wissensgraphen sichern Fakten ab. Verhindert falsche Fristen und erfundene Modulvoraussetzungen."
                    : "Deterministic knowledge graphs anchor campus facts, preventing false deadlines and hallucinated course prerequisites."}
                </p>
              </div>

              <div className="mt-4 inline-flex items-center gap-1.5 text-xs text-[#f45d12] font-semibold">
                <ShieldCheck className="size-4" />
                <span>{isDe ? "100% Fakten-Sicherheit" : "Grounded Authority"}</span>
              </div>
            </div>

            {/* Card 6: Shortcut Keys (Bottom Wide Card spanning 2 cols) */}
            <div className="sm:col-span-2 rounded-3xl border border-slate-200/80 bg-white/95 text-slate-900 shadow-xl transition-all hover:border-slate-300 dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white dark:hover:border-white/20 p-6 sm:p-7 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <h4 className="text-base font-bold text-slate-900 dark:text-white">
                  {isDe ? "Schnellzugriff & GEObot" : "Shortcut Keys"}
                </h4>
                <p className="text-xs text-slate-500 dark:text-white/55 mt-1">
                  {isDe
                    ? "Öffnen Sie GEObot und die Schnellauswahl jederzeit mit ⌘J."
                    : "Open GEObot and quick actions anytime with ⌘J."}
                </p>
              </div>

              {/* Keyboard Key Chips */}
              <div className="flex items-center gap-2">
                <kbd className="inline-flex size-9 items-center justify-center rounded-xl border border-slate-200 bg-slate-100 font-mono text-sm font-semibold text-slate-800 shadow-xs dark:border-white/20 dark:bg-white/5 dark:text-white/90 dark:shadow-inner">
                  ⌘
                </kbd>
                <kbd className="inline-flex size-9 items-center justify-center rounded-xl border border-slate-200 bg-slate-100 font-mono text-sm font-semibold text-slate-800 shadow-xs dark:border-white/20 dark:bg-white/5 dark:text-white/90 dark:shadow-inner">
                  J
                </kbd>
              </div>
            </div>

          </div>

        </div>

      </div>
    </section>
  );
}
