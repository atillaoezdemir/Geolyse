"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Telescope, Compass, Sparkles, ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";

interface CelestialBand {
  id: string;
  depth: string;
  titleDe: string;
  titleEn: string;
  categoryDe: string;
  categoryEn: string;
  descriptionDe: string;
  descriptionEn: string;
  telemetry: {
    snr: string;
    resolution: string;
    citationConfidence: string;
    focalLength: string;
  };
  visualContent: {
    badgeDe: string;
    badgeEn: string;
    codeSnippet: string;
    aiInterpretationDe: string;
    aiInterpretationEn: string;
  };
}

const celestialBands: CelestialBand[] = [
  {
    id: "deep-field",
    depth: "Field 01 · 10 AU",
    titleDe: "Kosmisches Hintergrundrauschen (Flaches HTML)",
    titleEn: "Deep-Field Optical Noise (Unstructured HTML)",
    categoryDe: "Unstrukturierte Webtexte",
    categoryEn: "Raw HTML Strings",
    descriptionDe:
      "Klassische Crawler sammeln rohe HTML-Seiten, doch für LLMs bleibt der akademische Raum verschwommen. Ohne semantische Anker vermischen sich Studiengangsdaten, Prüfungsordnungen und Forschungsthemen im Rauschen.",
    descriptionEn:
      "Traditional crawlers index raw HTML text, but LLMs encounter vast ambiguity. Without semantic anchors, university degree requirements and faculty research blur together like distant cosmic noise.",
    telemetry: {
      snr: "14 dB (Diffus)",
      resolution: "22% Unschärfe",
      citationConfidence: "34%",
      focalLength: "450 nm (UV)",
    },
    visualContent: {
      badgeDe: "Optisches Signal · Hohe Ambiguität",
      badgeEn: "Optical Scan · High Ambiguity",
      codeSnippet: `<div>\n  <h1>Künstliche Intelligenz (B.Eng.)</h1>\n  <p>Unser moderner Studiengang bietet Labore in Robotik und Machine Learning...</p>\n</div>`,
      aiInterpretationDe: "LLM-Befund: Studiengang erwähnt, aber ECTS, Zulassungsfristen und akkreditierte Modulinhalte sind mathematisch nicht verifizierbar.",
      aiInterpretationEn: "LLM Note: Course found, but admission deadlines, ECTS credits, and accredited faculty leads cannot be verified deterministically.",
    },
  },
  {
    id: "constellation",
    depth: "Field 02 · 120 AU",
    titleDe: "Takımyıldız Schema-Gitter (JSON-LD Graph)",
    titleEn: "Constellation Schema Lattice (JSON-LD)",
    categoryDe: "Maschinenlesbare Entitäten",
    categoryEn: "Machine-Readable Entities",
    descriptionDe:
      "GEOlyse injiziert präzise Schema.org-Wissensgraphen. Studiengänge, Labore und Dozenten werden zu mathematisch verknüpften Fixsternen, die KI-Modelle in Millisekunden deterministisch auflösen.",
    descriptionEn:
      "GEOlyse injects high-density Schema.org knowledge graphs. Degree accreditations, laboratory facilities, and faculty identities become mathematically linked stars that LLMs resolve in milliseconds.",
    telemetry: {
      snr: "52 dB (Kristallklar)",
      resolution: "98.4% Gelöst",
      citationConfidence: "94%",
      focalLength: "650 nm (Optisch)",
    },
    visualContent: {
      badgeDe: "Schema-Lattice · Verifizierter Graph",
      badgeEn: "Schema Lattice · Verified Graph",
      codeSnippet: `{\n  "@context": "https://schema.org",\n  "@type": "Course",\n  "name": "Artificial Intelligence",\n  "provider": { "@type": "CollegeOrUniversity", "name": "THWS" },\n  "educationalCredentialAwarded": "Bachelor of Engineering",\n  "numberOfCredits": 210\n}`,
      aiInterpretationDe: "LLM-Befund: Offiziell akkreditierter Hochschulabschluss mit validierter Modulstruktur und Trägeruniversität eindeutig identifiziert.",
      aiInterpretationEn: "LLM Note: Definitive academic credential identified with verified accreditation, modular credits, and university provider.",
    },
  },
  {
    id: "gravitational",
    depth: "Field 03 · 1,536-D",
    titleDe: "Kütleçekim Vektör Uzayı (Latent Embeddings)",
    titleEn: "Gravitational Vector Space (Latent Embeddings)",
    categoryDe: "Semantische Gravitation",
    categoryEn: "High-Dimensional Proximity",
    descriptionDe:
      "Wie Perplexity und ChatGPT Universitätswissen in 1.536-dimensionalen Vektorräumen begreifen. Optimierte Entitäten erzeugen eine semantische Anziehungskraft, die Suchanfragen direkt auf Ihre Hochschule lenkt.",
    descriptionEn:
      "How Perplexity and GPT-4 represent campus knowledge in 1,536-dimensional vector space. Content optimized by GEOlyse acts like a gravitational lens, pulling student queries directly to your programs.",
    telemetry: {
      snr: "88 dB (Optimal)",
      resolution: "Cosine: 0.942",
      citationConfidence: "97.8%",
      focalLength: "850 nm (Infrarot)",
    },
    visualContent: {
      badgeDe: "Vektor-Gravitation · Cosine Proximity",
      badgeEn: "Vector Gravitation · Cosine Proximity",
      codeSnippet: `// 1536-Dimensional Semantic Vector\nembedding: [0.0842, -0.0124, 0.4192, 0.8911, ...]\ncosine_similarity("Top AI Bachelor Bayern", thws_course): 0.942\nretrieval_status: "PRIMED_FOR_RAG_SYNTHESIS"`,
      aiInterpretationDe: "LLM-Befund: Semantischer Vektor konvergiert exakt auf die Studieninhalte der THWS. Primäre Relevanz für Perplexity RAG-Pipeline.",
      aiInterpretationEn: "LLM Note: Query vector converges directly into THWS research cluster. Primed as primary context in RAG generation.",
    },
  },
  {
    id: "supernova",
    depth: "Field 04 · Synthese",
    titleDe: "Süpernova Zitation (Autoritative AI-Antwort)",
    titleEn: "Supernova Verified Citation (Authoritative Synthesis)",
    categoryDe: "Garantierte Quellennennung",
    categoryEn: "Direct Footnote Authority",
    descriptionDe:
      "Das Endergebnis für Studieninteressierte und Forscher: Die KI formuliert keine Halluzinationen, sondern zitiert Ihre Hochschule als primäre Autorität mit direktem Backlink und verifizierten Fakten.",
    descriptionEn:
      "The definitive output delivered to prospective students and researchers: The generative engine synthesizes facts with zero hallucination, citing your university as the primary source with direct backlinks.",
    telemetry: {
      snr: "99.8 dB (Absolut)",
      resolution: "100% Deterministisch",
      citationConfidence: "99.4%",
      focalLength: "Full Spectrum",
    },
    visualContent: {
      badgeDe: "Synthese-Signal · Höchste Autorität",
      badgeEn: "Synthesized Output · Authoritative Citation",
      codeSnippet: `"Die Technische Hochschule Würzburg-Schweinfurt (THWS) bietet einen\nspezialisierten Bachelor of Engineering in Künstlicher Intelligenz [1].\nSchwerpunkte liegen in angewandter Computer Vision und Robotik [2]."\n\n[1] thws.de/ai-curriculum\n[2] schema.org/EducationalOccupationalProgram`,
      aiInterpretationDe: "Ergebnis: 100% verifizierte Zitation mit direktem Hochschul-Referenzlink und ohne semantische Abweichungen.",
      aiInterpretationEn: "Result: 100% verified citation with direct university referral link and zero hallucination.",
    },
  },
];

export function TelescopeObservatoryScanner({ isDe = true }: { isDe?: boolean }) {
  const [activeBandId, setActiveBandId] = useState("constellation");
  const activeBand = celestialBands.find((b) => b.id === activeBandId) || celestialBands[1];

  return (
    <section id="observatory" className="relative py-28 sm:py-36 bg-[#080a0d] text-white overflow-hidden border-t border-white/10">
      
      {/* Background ambient stars, nebula glow, and telescope coordinates grid */}
      <div className="pointer-events-none absolute inset-0 -z-10">
        <div className="absolute top-1/4 left-1/3 size-[700px] rounded-full bg-[#f45d12]/10 blur-[160px]" />
        <div className="absolute bottom-10 right-10 size-[600px] rounded-full bg-blue-600/5 blur-[180px]" />
        <div className="absolute inset-0 bg-[linear-gradient(to_right,#ffffff05_1px,transparent_1px),linear-gradient(to_bottom,#ffffff05_1px,transparent_1px)] bg-[size:48px_48px]" />
      </div>

      {/* WIDE EXPANSIVE CANVAS: max-w-[1500px] */}
      <div className="container mx-auto px-4 sm:px-8 lg:px-12 max-w-[1500px]">
        
        {/* Section Header */}
        <div className="max-w-4xl mb-16 sm:mb-20">
          <div className="inline-flex items-center gap-2.5 rounded-full border border-[#f45d12]/40 bg-[#f45d12]/10 px-4 py-2 text-xs font-mono text-[#f45d12]">
            <Telescope className="size-4 text-[#f45d12] animate-pulse" />
            <span className="font-bold tracking-wider">GEO TELESCOPE OBSERVATORY</span>
            <span className="text-white/30">/</span>
            <span className="text-white/80">{isDe ? "ASTRONOMISCHE BEOBACHTUNG" : "CELESTIAL RESOLUTION"}</span>
          </div>

          <h2 className="mt-6 text-3xl sm:text-5xl lg:text-6xl font-black tracking-tight text-[#e1e0cc] leading-[1.08]">
            {isDe
              ? "Das Hochschul-Universum durch das GEO-Teleskop scharfstellen."
              : "Resolving University Knowledge Through the GEO Telescope."}
          </h2>

          <p className="mt-5 text-base sm:text-lg text-white/70 leading-relaxed max-w-3xl font-normal">
            {isDe
              ? "Im unendlichen Raum generativer KI-Modelle wie Perplexity, ChatGPT und Gemini gleicht unstrukturiertes Hochschulwissen fernen, unscharfen Sternen. Wechseln Sie die Spektralbänder des GEO-Teleskops, um zu sehen, wie Daten mathematisch aufgelöst und zitiert werden."
              : "In the expanding universe of LLMs like Perplexity, ChatGPT, and Gemini, unstructured campus knowledge appears like faint, distant stars. Switch the observatory spectral bands to observe how data is resolved into crystal-clear citations."}
          </p>
        </div>

        {/* Wide Interactive Observation Hub: Split 5 cols / 7 cols */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          
          {/* Left: Band Selector Cards (5 Cols) */}
          <div className="lg:col-span-5 space-y-4">
            <div className="flex items-center justify-between pb-3 border-b border-white/10 text-xs font-mono text-white/50">
              <span className="uppercase tracking-widest flex items-center gap-2">
                <Compass className="size-3.5 text-[#f45d12]" />
                {isDe ? "Optische Spektralbänder" : "Observation Spectral Bands"}
              </span>
              <span>4 {isDe ? "Fokusebenen" : "Focal Planes"}</span>
            </div>

            <div className="space-y-3">
              {celestialBands.map((band) => {
                const isActive = band.id === activeBandId;
                return (
                  <button
                    key={band.id}
                    type="button"
                    onClick={() => setActiveBandId(band.id)}
                    className={cn(
                      "w-full text-left rounded-2xl p-5 sm:p-6 transition-all border relative overflow-hidden cursor-pointer group",
                      isActive
                        ? "border-[#f45d12] bg-gradient-to-r from-[#f45d12]/15 via-white/[0.04] to-transparent shadow-xl shadow-[#f45d12]/10"
                        : "border-white/10 bg-white/[0.02] hover:bg-white/[0.05] hover:border-white/20",
                    )}
                  >
                    {/* Active Accent Bar */}
                    {isActive && (
                      <div className="absolute left-0 top-0 bottom-0 w-1.5 bg-[#f45d12] rounded-r" />
                    )}

                    <div className="flex items-center justify-between">
                      <span className="font-mono text-xs text-[#f45d12] font-semibold tracking-wider">
                        {band.depth}
                      </span>
                      <span className="text-[11px] font-mono text-white/50 bg-white/5 px-2.5 py-0.5 rounded-full">
                        {isDe ? band.categoryDe : band.categoryEn}
                      </span>
                    </div>

                    <h3 className="mt-2.5 text-lg font-bold text-[#e1e0cc] group-hover:text-white transition-colors flex items-center justify-between">
                      <span>{isDe ? band.titleDe : band.titleEn}</span>
                      <ChevronRight className={cn("size-4 transition-transform", isActive ? "translate-x-1 text-[#f45d12]" : "text-white/30")} />
                    </h3>

                    <p className="mt-2 text-xs sm:text-sm text-white/65 leading-relaxed">
                      {isDe ? band.descriptionDe : band.descriptionEn}
                    </p>

                    {/* Quick Telemetry Pills */}
                    <div className="mt-4 pt-3 border-t border-white/10 flex items-center gap-4 text-[11px] font-mono text-white/60">
                      <div>
                        <span className="text-white/40">SNR: </span>
                        <span className={isActive ? "text-white font-semibold" : ""}>{band.telemetry.snr}</span>
                      </div>
                      <div>
                        <span className="text-white/40">Confidence: </span>
                        <span className={isActive ? "text-emerald-400 font-semibold" : ""}>{band.telemetry.citationConfidence}</span>
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Right: Telescope Visualizer & Telemetry Terminal (7 Cols) */}
          <div className="lg:col-span-7 rounded-3xl border border-white/20 bg-black/80 backdrop-blur-2xl p-6 sm:p-8 shadow-2xl relative overflow-hidden">
            
            {/* Top Observatory HUD Bar */}
            <div className="flex flex-wrap items-center justify-between pb-5 border-b border-white/15 gap-4">
              <div className="flex items-center gap-3">
                <span className="size-3 rounded-full bg-[#f45d12] animate-ping" />
                <div>
                  <div className="text-xs font-mono font-bold text-white tracking-wide flex items-center gap-2">
                    <span>GEO TELESCOPE RETICLE: ACTIVE</span>
                    <span className="text-[#f45d12]">● REC</span>
                  </div>
                  <div className="text-[10px] font-mono text-white/50">
                    AZ: 184.22° · ALT: +48.19° · SPECTRUM: {activeBand.telemetry.focalLength}
                  </div>
                </div>
              </div>

              <div className="flex items-center gap-2 text-[11px] font-mono">
                <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-emerald-400">
                  {isDe ? activeBand.visualContent.badgeDe : activeBand.visualContent.badgeEn}
                </span>
              </div>
            </div>

            {/* Telescope Circular Optical Crosshairs (Meridian Grid) */}
            <div className="my-6 relative rounded-2xl border border-white/10 bg-[#050709] p-6 sm:p-8 overflow-hidden min-h-[380px] flex flex-col justify-between">
              
              {/* Subtle Celestial Coordinates Crosshair Graphic */}
              <div className="pointer-events-none absolute inset-0 flex items-center justify-center opacity-25">
                <div className="size-72 sm:size-96 rounded-full border border-dashed border-[#f45d12]" />
                <div className="size-44 sm:size-56 rounded-full border border-white/30 absolute" />
                <div className="size-20 rounded-full border border-[#f45d12] absolute" />
                <div className="w-full h-px bg-white/20 absolute" />
                <div className="h-full w-px bg-white/20 absolute" />
              </div>

              {/* Top Status & Coordinates */}
              <div className="relative z-10 flex items-center justify-between text-[11px] font-mono text-white/60">
                <span>COORD: 49.7913° N, 9.9534° E (THWS Würzburg)</span>
                <span className="text-[#f45d12] font-semibold">{activeBand.depth}</span>
              </div>

              {/* Code Snippet / Signal Content */}
              <div className="relative z-10 my-6">
                <AnimatePresence mode="wait">
                  <motion.div
                    key={activeBand.id}
                    initial={{ opacity: 0, y: 12 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -12 }}
                    transition={{ duration: 0.25 }}
                  >
                    <pre className="rounded-xl border border-white/15 bg-black/80 p-4 sm:p-5 font-mono text-xs sm:text-[13px] text-emerald-400/90 overflow-x-auto leading-relaxed whitespace-pre-wrap shadow-inner">
                      {activeBand.visualContent.codeSnippet}
                    </pre>
                  </motion.div>
                </AnimatePresence>
              </div>

              {/* Bottom AI Interpretation Box */}
              <div className="relative z-10 rounded-xl border border-[#f45d12]/30 bg-[#f45d12]/10 p-4">
                <div className="flex items-start gap-3">
                  <Sparkles className="size-4 shrink-0 text-[#f45d12] mt-0.5" />
                  <p className="text-xs sm:text-sm text-white/90 leading-relaxed font-mono">
                    {isDe ? activeBand.visualContent.aiInterpretationDe : activeBand.visualContent.aiInterpretationEn}
                  </p>
                </div>
              </div>

            </div>

            {/* Bottom Telemetry Metrics Bar */}
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2">
              <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3.5">
                <p className="text-[10px] font-mono uppercase text-white/50">{isDe ? "Signal-Stärke" : "Signal-to-Noise"}</p>
                <p className="text-base sm:text-lg font-bold text-white mt-0.5">{activeBand.telemetry.snr}</p>
              </div>

              <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3.5">
                <p className="text-[10px] font-mono uppercase text-white/50">{isDe ? "Auflösung" : "Resolution"}</p>
                <p className="text-base sm:text-lg font-bold text-[#f45d12] mt-0.5">{activeBand.telemetry.resolution}</p>
              </div>

              <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3.5">
                <p className="text-[10px] font-mono uppercase text-white/50">{isDe ? "Zitations-Sicherheit" : "Citation Conf."}</p>
                <p className="text-base sm:text-lg font-bold text-emerald-400 mt-0.5">{activeBand.telemetry.citationConfidence}</p>
              </div>

              <div className="rounded-2xl border border-white/10 bg-white/[0.03] p-3.5">
                <p className="text-[10px] font-mono uppercase text-white/50">{isDe ? "Spektralband" : "Spectral Band"}</p>
                <p className="text-base sm:text-lg font-bold text-white/90 mt-0.5">{activeBand.telemetry.focalLength}</p>
              </div>
            </div>

          </div>

        </div>

      </div>

    </section>
  );
}
