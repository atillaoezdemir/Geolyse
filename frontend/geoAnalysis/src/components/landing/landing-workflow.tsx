"use client";

import { Globe, BarChart3, Rocket } from "lucide-react";

interface LandingWorkflowProps {
  isDe?: boolean;
}

export function LandingWorkflow({ isDe = true }: LandingWorkflowProps) {
  const steps = [
    {
      num: "01",
      icon: Globe,
      titleDe: "Erfassung & Ingestion",
      titleEn: "Crawl & Ingestion",
      descDe:
        "Asynchrones Scannen von Hochschul-Webseiten, Fakultätsverzeichnissen und 80-seitigen PDF-Modulhandbüchern.",
      descEn:
        "Asynchronous crawling of university portals, faculty pages, and multi-page PDF module handbooks.",
      tagDe: "HTML & PDF Parser",
      tagEn: "HTML & PDF Parser",
    },
    {
      num: "02",
      icon: BarChart3,
      titleDe: "GEO-Score & Benchmarking",
      titleEn: "GEO Score & Benchmarking",
      descDe:
        "Messung der Zitationswahrscheinlichkeit (0–100) und Vergleich mit führenden Referenzuniversitäten.",
      descEn:
        "Calculating your 0–100 GEO Index and benchmarking citation share against peer institutions.",
      tagDe: "Multi-Model Audit",
      tagEn: "Multi-Model Audit",
    },
    {
      num: "03",
      icon: Rocket,
      titleDe: "Optimierung & Zitation",
      titleEn: "Optimization & Citation",
      descDe:
        "Automatische Generierung valider Schema.org JSON-LD Wissensgraphen für maximale Zitationsautorität in Perplexity & ChatGPT.",
      descEn:
        "Generating valid Schema.org JSON-LD knowledge graphs for maximum citation authority in Perplexity & ChatGPT.",
      tagDe: "JSON-LD & RAG Ready",
      tagEn: "JSON-LD & RAG Ready",
    },
  ];

  return (
    <section id="workflow" className="py-24 sm:py-32 bg-[#f8fafc] text-slate-900 border-t border-slate-200/80 dark:bg-[#050709] dark:text-white dark:border-white/10 relative transition-colors">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8 max-w-6xl">
        
        {/* Section Header */}
        <div className="text-center max-w-2xl mx-auto mb-14 sm:mb-20">
          <span className="text-xs font-mono uppercase tracking-widest text-[#f45d12] font-bold">
            {isDe ? "IN 3 SCHRITTEN" : "3-STEP WORKFLOW"}
          </span>
          <h2 className="mt-3 text-3xl sm:text-5xl font-extrabold tracking-tight text-slate-900 dark:text-white">
            {isDe ? "Wie GEOlyse funktioniert" : "How GEOlyse Works"}
          </h2>
          <p className="mt-4 text-base sm:text-lg text-slate-600 dark:text-white/60 leading-relaxed">
            {isDe
              ? "Vom unstrukturierten Campus-Webauftritt zur verifizierten Autorität in generativen Suchmaschinen."
              : "From unstructured campus web pages to verified citation authority in generative search engines."}
          </p>
        </div>

        {/* 3 Step Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 sm:gap-8">
          {steps.map((step) => {
            const Icon = step.icon;
            return (
              <div
                key={step.num}
                className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-900 shadow-lg transition-all hover:border-slate-300 dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white dark:hover:border-white/20 p-7 sm:p-8 flex flex-col justify-between relative group"
              >
                <div>
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-3xl sm:text-4xl font-black text-slate-200 group-hover:text-[#f45d12]/40 dark:text-white/20 transition-colors">
                      {step.num}
                    </span>
                    <div className="size-11 rounded-2xl bg-slate-100 border border-slate-200 flex items-center justify-center text-slate-700 group-hover:text-[#f45d12] dark:bg-white/5 dark:border-white/10 dark:text-white/80 transition-colors">
                      <Icon className="size-5" />
                    </div>
                  </div>

                  <h3 className="mt-6 text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? step.titleDe : step.titleEn}
                  </h3>

                  <p className="mt-3 text-sm text-slate-600 dark:text-white/60 leading-relaxed">
                    {isDe ? step.descDe : step.descEn}
                  </p>
                </div>

                <div className="mt-8 pt-4 border-t border-slate-100 dark:border-white/10">
                  <span className="inline-flex items-center gap-1.5 text-xs font-mono text-slate-500 dark:text-white/50">
                    <span className="size-1.5 rounded-full bg-[#f45d12]" />
                    {isDe ? step.tagDe : step.tagEn}
                  </span>
                </div>
              </div>
            );
          })}
        </div>

      </div>
    </section>
  );
}
