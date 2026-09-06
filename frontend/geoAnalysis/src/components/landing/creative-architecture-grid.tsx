"use client";

import { Cpu, FileCode, GitPullRequest, Bot, Activity, CheckCircle2 } from "lucide-react";
import { CpuArchitecture } from "@/components/ui/cpu-architecture";

export function CreativeArchitectureGrid({ isDe = true }: { isDe?: boolean }) {
  return (
    <section id="features" className="py-28 sm:py-36 bg-[#07090c] text-white border-t border-white/10 relative overflow-hidden">
      
      {/* Background ambient lighting */}
      <div className="pointer-events-none absolute inset-0 -z-10">
        <div className="absolute top-1/2 right-10 size-[600px] rounded-full bg-blue-600/5 blur-[170px]" />
        <div className="absolute bottom-10 left-10 size-[600px] rounded-full bg-[#f45d12]/10 blur-[170px]" />
      </div>

      {/* WIDE EXPANSIVE CANVAS: max-w-[1500px] */}
      <div className="container mx-auto px-4 sm:px-8 lg:px-12 max-w-[1500px]">
        
        {/* Section Header */}
        <div className="max-w-4xl mb-16 sm:mb-20">
          <div className="inline-flex items-center gap-2.5 rounded-full border border-white/15 bg-white/5 px-4 py-2 text-xs font-mono text-[#e1e0cc]">
            <Cpu className="size-4 text-[#f45d12]" />
            <span className="font-bold tracking-wider">
              {isDe ? "NEURONALE ARCHITEKTUR & PIPELINES" : "NEURAL ARCHITECTURE & SUITE"}
            </span>
          </div>

          <h2 className="mt-6 text-3xl sm:text-5xl lg:text-6xl font-black tracking-tight text-[#e1e0cc] leading-[1.08]">
            {isDe
              ? "Entwickelt für autonome Zitations-Autorität."
              : "Engineered for Autonomous Citation Authority."}
          </h2>

          <p className="mt-5 text-base sm:text-lg text-white/70 leading-relaxed max-w-3xl font-normal">
            {isDe
              ? "Fünf synchronisierte Module, die akademische Webstrukturen analysieren, verifizierbare Entitätsgraphen generieren und die Zitationsanteile in OpenAI, Anthropic und Perplexity überwachen."
              : "Five synchronized modules crawling academic structures, generating verifiable entity graphs, and monitoring LLM citation share across OpenAI, Anthropic, and Perplexity."}
          </p>
        </div>

        {/* Asymmetrical Bento Grid with Wide Proportions */}
        <div className="grid grid-cols-12 gap-6 sm:gap-8">
          
          {/* Card 1: CPU Architecture & Neural Core (Spans 8 cols on lg) */}
          <div className="col-span-12 lg:col-span-8 rounded-3xl border border-white/15 bg-gradient-to-br from-white/[0.07] via-white/[0.03] to-transparent p-6 sm:p-10 relative overflow-hidden flex flex-col justify-between shadow-2xl">
            <div>
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono text-[#f45d12] font-semibold tracking-wider">[MODULE 01]</span>
                <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3.5 py-1 text-xs font-mono text-emerald-400">
                  <Activity className="size-3 animate-pulse" />
                  {isDe ? "ECHTZEIT-PIPELINE" : "REAL-TIME PIPELINE"}
                </span>
              </div>
              <h3 className="mt-5 text-2xl sm:text-3xl font-bold text-[#e1e0cc]">
                {isDe ? "Autonomer LLM-Verarbeitungskern" : "Autonomous LLM Processing Core"}
              </h3>
              <p className="mt-3 text-sm sm:text-base text-white/70 max-w-2xl leading-relaxed">
                {isDe
                  ? "Prefect 2 Flow-Engines steuern asynchrone Web-Crawls, akademisches PDF-Brochure-Parsing und LLM-Prompt-Simulationen parallel über modernste API-Endpunkte."
                  : "Prefect 2 flow engines orchestrate asynchronous web crawls, academic PDF brochure parsing, and LLM prompt simulations across OpenAI, Anthropic, and Perplexity APIs."}
              </p>
            </div>

            {/* Glowing SVG Architecture Graphic */}
            <div className="mt-8 rounded-2xl border border-white/10 bg-black/65 p-4 sm:p-8 overflow-hidden relative">
              <div className="h-48 sm:h-56 w-full flex items-center justify-center">
                <CpuArchitecture className="text-[#f45d12]/80 w-full h-full scale-105" text="GEOLYSE-CORE" />
              </div>
              <div className="mt-4 flex items-center justify-between text-xs font-mono text-white/50 border-t border-white/10 pt-3">
                <span>THWS DEPLOYMENT CLUSTER</span>
                <span className="text-[#f45d12] font-semibold">ASYNC WORKER FLOW v2.6</span>
              </div>
            </div>
          </div>

          {/* Card 2: 0-100 Multidimensional GEO Score (Spans 4 cols on lg) */}
          <div className="col-span-12 lg:col-span-4 rounded-3xl border border-[#f45d12]/40 bg-gradient-to-br from-[#f45d12]/15 via-white/[0.04] to-transparent p-6 sm:p-10 flex flex-col justify-between shadow-2xl">
            <div>
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono text-[#f45d12] font-semibold tracking-wider">[MODULE 02]</span>
                <span className="text-xs font-mono text-white/50">COMPOSITE INDEX</span>
              </div>
              <h3 className="mt-5 text-2xl sm:text-3xl font-bold text-[#e1e0cc]">
                {isDe ? "0–100 GEO Score" : "0–100 GEO Score"}
              </h3>
              <p className="mt-3 text-sm text-white/70 leading-relaxed">
                {isDe
                  ? "Eine mathematische Metrik zur Messung von KI-Sichtbarkeit, Schema-Konsistenz, Entitätsvertrauen und Halluzinationsresistenz."
                  : "A mathematical metric measuring AI discoverability, schema consistency, entity confidence, and hallucination resistance."}
              </p>
            </div>

            {/* Big Score Typography */}
            <div className="my-8 text-center p-6 sm:p-8 rounded-2xl border border-white/10 bg-black/60 backdrop-blur-md">
              <span className="font-mono text-7xl sm:text-8xl font-black text-transparent bg-clip-text bg-gradient-to-r from-[#f45d12] via-amber-400 to-[#e1e0cc]">
                89.4
              </span>
              <p className="mt-2 text-xs font-mono uppercase tracking-widest text-emerald-400 font-bold">
                {isDe ? "AUTORITATIVER ZITATIONSGRAD" : "AUTHORITATIVE CITATION GRADE"}
              </p>
            </div>

            <div className="space-y-3 text-xs font-mono text-white/60">
              <div className="flex justify-between">
                <span>{isDe ? "Perplexity Abrufrate" : "Perplexity Recall"}</span>
                <span className="text-white font-bold">94.8%</span>
              </div>
              <div className="w-full bg-white/10 h-1.5 rounded-full overflow-hidden">
                <div className="bg-[#f45d12] h-full w-[94.8%]" />
              </div>
            </div>
          </div>

          {/* Card 3: GEObot AI Copilot (Spans 4 cols on lg) */}
          <div className="col-span-12 lg:col-span-4 rounded-3xl border border-white/15 bg-white/[0.03] p-6 sm:p-8 flex flex-col justify-between shadow-2xl">
            <div>
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono text-[#f45d12] font-semibold">[MODULE 03]</span>
                <Bot className="size-5 text-[#f45d12]" />
              </div>
              <h3 className="mt-4 text-xl font-bold text-[#e1e0cc]">
                {isDe ? "GEObot KI-Copilot" : "GEObot AI Copilot"}
              </h3>
              <p className="mt-2 text-sm text-white/70 leading-relaxed">
                {isDe
                  ? "Spezialisierte Dialog-Intelligenz für Hochschulcurricula, die Web- und Marketingteams bei der perfekten Schema-Implementierung berät."
                  : "Conversational intelligence specialized in university curricula, advising web teams on exact schema implementations."}
              </p>
            </div>

            <div className="mt-6 rounded-2xl border border-white/10 bg-black/70 p-4 text-xs font-mono text-white/80 space-y-2.5">
              <div className="text-[10px] text-[#f45d12] uppercase tracking-wider font-bold">
                {isDe ? "Aktive Empfehlung:" : "Active Recommendation:"}
              </div>
              <p className="text-white/90 leading-relaxed font-sans text-xs">
                {isDe
                  ? "„CourseInstance-Schema auf Bachelor KI fehlt. Das Einfügen erhöht die Perplexity-Zitationswahrscheinlichkeit um +38%.“"
                  : "„CourseInstance schema missing on Bachelor Artificial Intelligence page. Applying snippet increases Perplexity degree extraction by +38%.“"}
              </p>
              <div className="pt-2 border-t border-white/10 flex justify-between items-center text-[10px] text-white/40">
                <span>Confidence: 0.98</span>
                <span className="text-emerald-400 font-semibold flex items-center gap-1">
                  <CheckCircle2 className="size-3" />
                  Ready
                </span>
              </div>
            </div>
          </div>

          {/* Card 4: Academic PDF Brochure Parser (Spans 4 cols on lg) */}
          <div className="col-span-12 lg:col-span-4 rounded-3xl border border-white/15 bg-white/[0.03] p-6 sm:p-8 flex flex-col justify-between shadow-2xl">
            <div>
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono text-[#f45d12] font-semibold">[MODULE 04]</span>
                <FileCode className="size-5 text-blue-400" />
              </div>
              <h3 className="mt-4 text-xl font-bold text-[#e1e0cc]">
                {isDe ? "PDF-Broschüren Ingestion" : "Deep PDF Brochure Ingestion"}
              </h3>
              <p className="mt-2 text-sm text-white/70 leading-relaxed">
                {isDe
                  ? "Hochschuldetails verbergen sich oft in 80-seitigen PDF-Modulhandbüchern. GEOlyse extrahiert und überführt sie in strukturierte Wissensgraphen."
                  : "University degree specifications often hide inside 80-page PDF documents. GEOlyse extracts and converts them into structured knowledge."}
              </p>
            </div>

            <div className="mt-6 rounded-2xl border border-white/10 bg-black/70 p-4 font-mono text-xs text-white/70 space-y-2">
              <div className="flex items-center justify-between text-white/50 text-[10px]">
                <span>PARSER LOG</span>
                <span className="text-emerald-400">STATUS: 200 OK</span>
              </div>
              <p className="text-blue-300 text-[11px] truncate">
                &gt; Modulhandbuch_Kuenstliche_Intelligenz_2026.pdf
              </p>
              <p className="text-white/40 text-[10px]">
                {isDe ? "Extrahiert: 42 Module, 210 ECTS, 18 Dozenten" : "Extracted: 42 modules, 210 ECTS, 18 faculty links"}
              </p>
            </div>
          </div>

          {/* Card 5: Academic Peer Benchmarking (Spans 4 cols on lg) */}
          <div className="col-span-12 lg:col-span-4 rounded-3xl border border-white/15 bg-white/[0.03] p-6 sm:p-8 flex flex-col justify-between shadow-2xl">
            <div>
              <div className="flex items-center justify-between">
                <span className="text-xs font-mono text-[#f45d12] font-semibold">[MODULE 05]</span>
                <GitPullRequest className="size-5 text-purple-400" />
              </div>
              <h3 className="mt-4 text-xl font-bold text-[#e1e0cc]">
                {isDe ? "Peer-Benchmarking" : "Peer University Benchmarking"}
              </h3>
              <p className="mt-2 text-sm text-white/70 leading-relaxed">
                {isDe
                  ? "Vergleichen Sie, wie Ihre Hochschule beim KI-Zitationsanteil im Vergleich zu regionalen und bundesweiten Mitbewerbern abschneidet."
                  : "Measure how your university ranks in AI citation share compared to regional and national technical universities."}
              </p>
            </div>

            <div className="mt-6 rounded-2xl border border-white/10 bg-black/70 p-4 space-y-3 font-mono text-xs">
              <div className="flex justify-between items-center">
                <span className="text-[#f45d12] font-bold">THWS (Ihre Hochschule)</span>
                <span className="text-white font-bold">89.4%</span>
              </div>
              <div className="flex justify-between items-center text-white/60">
                <span>Cluster-Durchschnitt</span>
                <span>71.2%</span>
              </div>
              <div className="flex justify-between items-center text-white/40">
                <span>Klassisches Web (SEO)</span>
                <span>48.0%</span>
              </div>
            </div>
          </div>

        </div>

      </div>
    </section>
  );
}
