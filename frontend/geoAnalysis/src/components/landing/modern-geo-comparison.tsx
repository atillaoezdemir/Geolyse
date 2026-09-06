"use client";

import { Check, X, Compass } from "lucide-react";

interface ModernGeoComparisonProps {
  isDe?: boolean;
}

export function ModernGeoComparison({ isDe = true }: ModernGeoComparisonProps) {
  return (
    <section id="what-is-geo" className="py-24 sm:py-32 bg-[#f1f5f9] text-slate-900 border-t border-slate-200/80 dark:bg-[#080b0e] dark:text-white dark:border-white/10 relative overflow-hidden transition-colors">
      {/* Background ambient lighting */}
      <div className="pointer-events-none absolute inset-0 -z-10 flex items-center justify-center">
        <div className="h-[400px] w-[700px] rounded-full bg-blue-600/5 blur-[160px]" />
      </div>

      <div className="container mx-auto px-4 sm:px-6 lg:px-8 max-w-5xl">
        
        {/* Section Header */}
        <div className="text-center max-w-3xl mx-auto mb-14 sm:mb-20">
          <div className="inline-flex items-center gap-2 rounded-full border border-slate-300/80 bg-white/90 px-3.5 py-1 text-xs font-mono text-[#f45d12] mb-4 shadow-xs dark:border-white/15 dark:bg-white/5">
            <Compass className="size-3.5" />
            <span>{isDe ? "DER PARADIGMENWECHSEL" : "THE PARADIGM SHIFT"}</span>
          </div>

          <h2 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-slate-900 dark:text-white leading-tight">
            {isDe
              ? "Von 10 blauen Links zu direkten KI-Antworten"
              : "From 10 Blue Links to Direct AI Synthesis"}
          </h2>

          <p className="mt-4 text-base sm:text-lg text-slate-600 dark:text-white/60 leading-relaxed">
            {isDe
              ? "Studieninteressierte und Forschende durchforsten keine Dutzenden Tabs mehr. Sie stellen konkrete Fragen an Perplexity, ChatGPT und Gemini."
              : "Students and researchers no longer scroll through dozens of search result links. They ask AI engines for immediate synthesis."}
          </p>
        </div>

        {/* Side-by-side Comparison Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 sm:gap-8 items-stretch">
          
          {/* Card 1: Traditional SEO */}
          <div className="rounded-3xl border border-slate-200/80 bg-white p-7 sm:p-9 flex flex-col justify-between shadow-lg transition-all hover:border-slate-300 dark:border-white/10 dark:bg-[#0e1217]/80 dark:hover:border-white/20">
            <div>
              <div className="flex items-center justify-between pb-5 border-b border-slate-100 dark:border-white/10">
                <span className="text-xs font-mono text-slate-400 dark:text-white/40 uppercase tracking-wider">
                  {isDe ? "Gestern · 1998–2023" : "Yesterday · 1998–2023"}
                </span>
                <span className="rounded-full bg-slate-100 border border-slate-200 px-2.5 py-0.5 text-xs text-slate-600 dark:bg-white/5 dark:border-white/10 dark:text-white/50 font-medium">
                  {isDe ? "Klassisches SEO" : "Classic SEO"}
                </span>
              </div>

              <h3 className="mt-5 text-xl font-bold text-slate-900 dark:text-white/90">
                {isDe ? "Keyword-Optimierung & SERP" : "Keyword Optimization & SERP"}
              </h3>

              <p className="mt-2 text-sm text-slate-600 dark:text-white/55 leading-relaxed">
                {isDe
                  ? "Entwickelt für alte Web-Crawler, die reine Wortübereinstimmungen zählen, anstatt akademische Zusammenhänge zu verstehen."
                  : "Designed for classic search crawlers that count raw keyword density without latent conceptual understanding."}
              </p>

              {/* Bullet points */}
              <ul className="mt-6 space-y-3.5 text-sm text-slate-700 dark:text-white/60">
                <li className="flex items-start gap-3">
                  <div className="size-5 rounded-full bg-red-500/10 border border-red-500/20 flex items-center justify-center shrink-0 mt-0.5">
                    <X className="size-3 text-red-500 dark:text-red-400" />
                  </div>
                  <span>{isDe ? "Unstrukturierte HTML-Seiten und starre PDF-Broschüren" : "Unstructured HTML pages and opaque PDF curricula"}</span>
                </li>
                <li className="flex items-start gap-3">
                  <div className="size-5 rounded-full bg-red-500/10 border border-red-500/20 flex items-center justify-center shrink-0 mt-0.5">
                    <X className="size-3 text-red-500 dark:text-red-400" />
                  </div>
                  <span>{isDe ? "Studierende müssen 15+ Tabs mühsam manuell vergleichen" : "Students manually open 15+ tabs to compare campuses"}</span>
                </li>
                <li className="flex items-start gap-3">
                  <div className="size-5 rounded-full bg-red-500/10 border border-red-500/20 flex items-center justify-center shrink-0 mt-0.5">
                    <X className="size-3 text-red-500 dark:text-red-400" />
                  </div>
                  <span>{isDe ? "KI-Modelle halluzinieren bei Fristen und Voraussetzungen" : "AI models hallucinate application deadlines and requirements"}</span>
                </li>
              </ul>
            </div>

            {/* Bottom SERP snippet mock */}
            <div className="mt-8 rounded-2xl border border-slate-200 bg-slate-50/80 p-4 font-mono text-xs text-slate-500 dark:border-white/10 dark:bg-black/40 dark:text-white/40 space-y-1">
              <div className="text-slate-800 dark:text-white/60 font-sans font-medium text-xs truncate">
                {isDe ? "Hochschule Studiengang-Übersicht – PDF Download" : "Campus Study Programs Overview - PDF Download"}
              </div>
              <div className="text-[11px] text-slate-400 dark:text-white/30 truncate">
                thws.de/studiengaenge/uebersicht
              </div>
            </div>
          </div>

          {/* Card 2: Generative Engine Optimization (GEO) */}
          <div className="rounded-3xl border border-[#f45d12]/40 bg-gradient-to-br from-[#f45d12]/8 via-white to-white shadow-xl transition-all hover:border-[#f45d12]/60 dark:border-[#f45d12]/35 dark:bg-gradient-to-br dark:from-[#f45d12]/10 dark:via-[#0e1217] dark:to-[#0e1217] dark:hover:border-[#f45d12]/50 p-7 sm:p-9 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between pb-5 border-b border-orange-200/50 dark:border-white/10">
                <span className="text-xs font-mono text-[#f45d12] uppercase tracking-wider font-semibold">
                  {isDe ? "Heute & Zukunft · 2024+" : "Today & Future · 2024+"}
                </span>
                <span className="rounded-full bg-[#f45d12]/15 border border-[#f45d12]/30 px-2.5 py-0.5 text-xs text-[#f45d12] font-semibold">
                  GEOlyse Engine
                </span>
              </div>

              <h3 className="mt-5 text-xl font-bold text-slate-900 dark:text-white">
                {isDe ? "Generative Engine Optimization (GEO)" : "Generative Engine Optimization (GEO)"}
              </h3>

              <p className="mt-2 text-sm text-slate-700 dark:text-white/70 leading-relaxed">
                {isDe
                  ? "Verbindet Studiengänge, Labore und Fristen als verifizierten Wissensgraphen direkt mit den neuronalen RAG-Pipelines führender LLMs."
                  : "Connects degree programs, faculties, and deadlines as verifiable knowledge graphs directly into leading LLM RAG pipelines."}
              </p>

              {/* Bullet points */}
              <ul className="mt-6 space-y-3.5 text-sm text-slate-800 dark:text-white/80">
                <li className="flex items-start gap-3">
                  <div className="size-5 rounded-full bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center shrink-0 mt-0.5">
                    <Check className="size-3 text-emerald-600 dark:text-emerald-400" />
                  </div>
                  <span>{isDe ? "Strukturierter Schema.org JSON-LD Wissensgraph" : "Machine-verifiable Schema.org JSON-LD entity graph"}</span>
                </li>
                <li className="flex items-start gap-3">
                  <div className="size-5 rounded-full bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center shrink-0 mt-0.5">
                    <Check className="size-3 text-emerald-600 dark:text-emerald-400" />
                  </div>
                  <span>{isDe ? "Garantierte Fußnoten-Zitation [1] mit klickbarem Hochschullink" : "Authoritative footnote citation [1] with direct campus link"}</span>
                </li>
                <li className="flex items-start gap-3">
                  <div className="size-5 rounded-full bg-emerald-500/15 border border-emerald-500/30 flex items-center justify-center shrink-0 mt-0.5">
                    <Check className="size-3 text-emerald-600 dark:text-emerald-400" />
                  </div>
                  <span>{isDe ? "100% Fakten-Immunität gegen KI-Erfindungen und Halluzinationen" : "100% hallucination resistance with verified ground truth"}</span>
                </li>
              </ul>
            </div>

            {/* Direct Answer Synthesis mock */}
            <div className="mt-8 rounded-2xl border border-emerald-300 bg-emerald-50/90 text-emerald-950 dark:border-emerald-500/20 dark:bg-emerald-950/20 dark:text-emerald-200/90 p-4 font-mono text-xs space-y-1.5">
              <div className="flex items-center justify-between text-[11px] text-emerald-700 dark:text-emerald-400 font-semibold font-sans">
                <span>{isDe ? "Perplexity-Synthese" : "Perplexity Synthesis"}</span>
                <span className="text-[10px] bg-emerald-100 text-emerald-800 dark:bg-emerald-500/20 dark:text-emerald-300 px-2 py-0.5 rounded-full font-medium">Verifiziert [1]</span>
              </div>
              <p className="text-[11px] text-slate-800 dark:text-white/80 font-sans leading-relaxed">
                {isDe
                  ? "„Die THWS bietet den Bachelor Künstliche Intelligenz mit 210 ECTS und integriertem Praxissemester [1]. Bewerbungsfrist: 15. Juli.“"
                  : "„THWS offers the B.Eng. in Artificial Intelligence with 210 ECTS and mandatory internship semester [1]. Deadline: July 15.“"}
              </p>
            </div>
          </div>

        </div>

      </div>
    </section>
  );
}
