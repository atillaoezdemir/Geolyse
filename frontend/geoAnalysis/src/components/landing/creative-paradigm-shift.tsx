"use client";

import { useState } from "react";
import { Globe2, Layers, Cpu, Users, ShieldCheck, Check, X, Terminal } from "lucide-react";
import { cn } from "@/lib/utils";

interface ComparisonPillar {
  id: string;
  icon: typeof Globe2;
  tabTitleDe: string;
  tabTitleEn: string;
  taglineDe: string;
  taglineEn: string;
  seo: {
    titleDe: string;
    titleEn: string;
    pointsDe: string[];
    pointsEn: string[];
    sampleCode: string;
    verdictDe: string;
    verdictEn: string;
  };
  geo: {
    titleDe: string;
    titleEn: string;
    pointsDe: string[];
    pointsEn: string[];
    sampleCode: string;
    verdictDe: string;
    verdictEn: string;
  };
  simulationPromptDe: string;
  simulationPromptEn: string;
  simulationOutputDe: string;
  simulationOutputEn: string;
}

const pillars: ComparisonPillar[] = [
  {
    id: "architecture",
    icon: Layers,
    tabTitleDe: "1. Informationsarchitektur",
    tabTitleEn: "1. Information Architecture",
    taglineDe: "2D Flaches HTML vs. 3D Semantischer Wissensgraph",
    taglineEn: "2D Flat HTML vs. 3D Semantic Knowledge Graph",
    seo: {
      titleDe: "Traditionelles Web-SEO (1998–2023)",
      titleEn: "Traditional Web SEO (1998–2023)",
      pointsDe: [
        "Unstrukturierte HTML-Seiten und starre PDF-Modulhandbücher",
        "Keyword-Dichte und künstliche Metatag-Optimierung",
        "KI-Crawler scheitern an unklaren Zusammenhängen",
      ],
      pointsEn: [
        "Unstructured HTML pages and static PDF course brochures",
        "Keyword stuffing and repetitive meta-tag manipulation",
        "Crawler bots fail to connect faculty credentials with courses",
      ],
      sampleCode: `<meta name="keywords" content="KI Studium, THWS, Bayern">\n<p>Wir bieten hervorragende Studiengänge an...</p>`,
      verdictDe: "Status: Veraltet · Für LLM-Synthese unzureichend",
      verdictEn: "Status: Deprecated · Blind to generative LLMs",
    },
    geo: {
      titleDe: "Generative Engine Optimization (GEO)",
      titleEn: "Generative Engine Optimization (GEO)",
      pointsDe: [
        "Mathematisch verifizierbare Schema.org JSON-LD Entitätsgitter",
        "Deterministische Verknüpfung von ECTS, Akkreditierung und Laboren",
        "Zero-Latency Ingestion für Perplexity, SearchGPT und Gemini",
      ],
      pointsEn: [
        "Machine-verifiable Schema.org JSON-LD entity lattices",
        "Deterministic linkage of ECTS credits, accreditation & labs",
        "Zero-latency ingestion for Perplexity, SearchGPT, and Gemini",
      ],
      sampleCode: `{\n  "@type": "Course",\n  "name": "Artificial Intelligence (B.Eng.)",\n  "provider": { "@type": "CollegeOrUniversity", "name": "THWS" },\n  "hasCourseInstance": { "courseMode": "Full-Time", "credits": 210 }\n}`,
      verdictDe: "Status: Aktiv · Höchste LLM-Entitätsautorität",
      verdictEn: "Status: Active · Maximum entity confidence",
    },
    simulationPromptDe: "Prompt: 'Welche bayerische Hochschule hat ein akkreditiertes KI-Bachelor-Programm?'",
    simulationPromptEn: "Prompt: 'Which Bavarian university offers an accredited AI Bachelor degree?'",
    simulationOutputDe: "Perplexity Synthese: 'Die Technische Hochschule Würzburg-Schweinfurt (THWS) bietet den Bachelor Künstliche Intelligenz mit 210 ECTS [1]. Forschungsschwerpunkte umfassen Robotik und Computer Vision.'",
    simulationOutputEn: "Perplexity Synthesis: 'The Technical University of Applied Sciences Würzburg-Schweinfurt (THWS) offers the B.Eng. in Artificial Intelligence with 210 ECTS [1]. Core focuses include autonomous robotics.'",
  },
  {
    id: "discovery",
    icon: Cpu,
    tabTitleDe: "2. Keşif & Retrieval",
    tabTitleEn: "2. Retrieval & Discovery",
    taglineDe: "Keyword-Crawler vs. Vektorraum-Embeddings (RAG)",
    taglineEn: "Keyword Crawlers vs. Vector Embeddings (RAG)",
    seo: {
      titleDe: "Klassisches Suchmaschinen-Crawling",
      titleEn: "Classic Search Engine Crawling",
      pointsDe: [
        "Indexierung basiert auf reiner Wortübereinstimmung (Exact Match)",
        "Studiengänge ohne exakte Begriffstreffer werden ignoriert",
        "Kein semantisches Verständnis für akademische Kontexte",
      ],
      pointsEn: [
        "Indexing based purely on token & keyword frequency",
        "Programs without exact keyword matches get omitted",
        "Zero latent understanding of cross-disciplinary research",
      ],
      sampleCode: `// Altes PageRank-Modell\nscore = tf_idf(query_terms, page_html) * pagerank(inbound_links);`,
      verdictDe: "Beschränkt auf statische Webseiten-Links",
      verdictEn: "Confined to raw keyword matching",
    },
    geo: {
      titleDe: "Neuronale Vektor-Gravitation (GEO)",
      titleEn: "Neural Vector Gravitation (GEO)",
      pointsDe: [
        "1.536-dimensionale Einbettung (Embeddings) in OpenAI & Anthropic Modellen",
        "Semantische Nähe: Fragen nach 'Robotertechnik' finden sofort den KI-Studiengang",
        "Optimierte Daten werden mit höchster Priorität in den RAG-Kontext geladen",
      ],
      pointsEn: [
        "1,536-dimensional embeddings in OpenAI, Anthropic & Perplexity",
        "High cosine similarity: queries for 'Autonomous Systems' match AI curriculum",
        "Optimized institutional nodes are primed for primary RAG retrieval",
      ],
      sampleCode: `// Modernes GEO Vektor-Retrieval\ncosine_dist = dot(query_embedding, campus_entity_vector);\n// Rank #1: thws.de/ai-bachelor (Score: 0.948)`,
      verdictDe: "Mathematische Konvergenz in LLM-Vektorräumen",
      verdictEn: "Mathematical convergence in LLM vector spaces",
    },
    simulationPromptDe: "Prompt: 'Wo kann ich in Franken praxisnah autonome Robotik studieren?'",
    simulationPromptEn: "Prompt: 'Where in Franconia can I study applied autonomous robotics?'",
    simulationOutputDe: "SearchGPT: 'An der THWS Würzburg-Schweinfurt ist autonome Robotik ein fester Modulbaustein des Bachelorstudiengangs Künstliche Intelligenz [1].'",
    simulationOutputEn: "SearchGPT: 'At THWS Würzburg-Schweinfurt, applied robotics is a core modular track of the Artificial Intelligence curriculum [1].'",
  },
  {
    id: "behavior",
    icon: Users,
    tabTitleDe: "3. Nutzerverhalten",
    tabTitleEn: "3. User & Student Behavior",
    taglineDe: "10 Blaue Links anklicken vs. Direkte Antwortsynthese",
    taglineEn: "Clicking 10 Blue Links vs. Direct Answer Synthesis",
    seo: {
      titleDe: "Früheres Suchverhalten (2000–2022)",
      titleEn: "Legacy Search Paradigm (2000–2022)",
      pointsDe: [
        "Studieninteressierte öffnen 15 bis 20 Tabs verschiedener Unis",
        "Mühsames manuelles Vergleichen unübersichtlicher Webseiten",
        "Hohe Abbruchraten durch veraltete PDF-Broschüren",
      ],
      pointsEn: [
        "Prospective students open 15–20 browser tabs across campuses",
        "Exhausting manual cross-comparison of convoluted websites",
        "High bounce rates caused by unreadable 60-page PDF curricula",
      ],
      sampleCode: `Google SERP Result #1: "THWS AI Course - Click here to open PDF"\nGoogle SERP Result #2: "Forum: How good is Munich AI?"`,
      verdictDe: "Fragmentiert · Hoher kognitiver Aufwand",
      verdictEn: "Fragmented · High cognitive search fatigue",
    },
    geo: {
      titleDe: "Generative Konversation (GEO)",
      titleEn: "Generative Conversation (GEO)",
      pointsDe: [
        "Studierende fragen: 'Vergleiche THWS und TU München bzgl. KI-Praxisanteil'",
        "Die KI liefert eine fertig synthetisierte Tabelle in Sekundenschnelle",
        "Nur Hochschulen mit validierter GEO-Struktur werden korrekt gelistet",
      ],
      pointsEn: [
        "Students prompt: 'Compare THWS vs TUM for hands-on robotics labs'",
        "The AI produces a definitive synthesized comparison in seconds",
        "Only universities with structured GEO schema are cited accurately",
      ],
      sampleCode: `Synthesized Direct Answer:\n| Kriterium | THWS Würzburg | TU München |\n| Praxisanteil | 1 Praxissemester (Akkreditiert) [1] | Forschungsorientiert |\n| ECTS | 210 ECTS | 180 ECTS |`,
      verdictDe: "Deterministisch · Direkte Zitation als Autorität",
      verdictEn: "Immediate · First-citation authority",
    },
    simulationPromptDe: "Prompt: 'Bietet der THWS KI-Bachelor ein integriertes Praxissemester?'",
    simulationPromptEn: "Prompt: 'Does the THWS AI bachelor include an integrated internship semester?'",
    simulationOutputDe: "ChatGPT: 'Ja, das Studium an der THWS umfasst 7 Semester (210 ECTS) inklusive eines verbindlichen praktischen Studiensemesters im 5. Semester [1].'",
    simulationOutputEn: "ChatGPT: 'Yes, the degree at THWS spans 7 semesters (210 ECTS) including a mandatory internship semester in semester 5 [1].'",
  },
  {
    id: "trust",
    icon: ShieldCheck,
    tabTitleDe: "4. Vertrauen & Zitation",
    tabTitleEn: "4. Trust & Hallucination Resistance",
    taglineDe: "Backlink-Manipulation vs. Mathematische Fakten-Immunität",
    taglineEn: "Backlink Farming vs. Mathematical Factual Grounding",
    seo: {
      titleDe: "SEO: Manipulierbare Backlinks",
      titleEn: "SEO: Vulnerable Backlinks",
      pointsDe: [
        "Autorität wurde durch künstlich gekaufte oder getauschte Links erzeugt",
        "Inhaltliche Richtigkeit von Fristen spielte für Google kaum eine Rolle",
        "KI-Modelle halluzinieren häufig bei fehlender Primärquellen-Struktur",
      ],
      pointsEn: [
        "Domain authority manufactured via reciprocal link exchanges",
        "Factual accuracy of application dates was secondary to PageRank",
        "LLMs hallucinate admission deadlines when clear ground truth is missing",
      ],
      sampleCode: `<a href="thws.de" rel="dofollow">Top University</a> // Leicht manipulierbar`,
      verdictDe: "Gefahr von Halluzinationen über Ihre Hochschule",
      verdictEn: "Prone to AI hallucinations about your programs",
    },
    geo: {
      titleDe: "GEO: Halluzinationsresistente Autorität",
      titleEn: "GEO: Grounded Hallucination Immunity",
      pointsDe: [
        "Faktendichte im Knowledge Graph verhindert, dass LLMs falsche Fristen erfinden",
        "Verlinkung über offizielle Schema-Vokabulare (EducationalOccupationalProgram)",
        "Garantierte Quellennennung als Fußnote [1] mit klickbarem Hochschul-Link",
      ],
      pointsEn: [
        "Factual graph density stops LLMs from inventing bogus deadlines",
        "Standardized grounding via EducationalOccupationalProgram schema",
        "Guaranteed authoritative footnote citation [1] driving genuine student traffic",
      ],
      sampleCode: `{\n  "@type": "EducationalOccupationalProgram",\n  "applicationStartDate": "2025-05-01",\n  "applicationDeadline": "2025-07-15",\n  "educationalProgramMode": "In-Person"\n}`,
      verdictDe: "100% Fakten-Immunität · Garantierte Zitation",
      verdictEn: "100% Hallucination resistance · Direct citation link",
    },
    simulationPromptDe: "Prompt: 'Bis wann kann ich mich für das Wintersemester an der THWS bewerben?'",
    simulationPromptEn: "Prompt: 'What is the application deadline for winter intake at THWS?'",
    simulationOutputDe: "Gemini: 'Die Bewerbungsfrist für den Bachelor KI an der THWS endet am 15. Juli [1]. Die Bewerbung erfolgt über das offizielle Bewerbungsportal [2].'",
    simulationOutputEn: "Gemini: 'Applications for the B.Eng. in Artificial Intelligence at THWS close on July 15th [1]. Applications are submitted directly via the campus portal [2].'",
  },
];

export function CreativeParadigmShift({ isDe = true }: { isDe?: boolean }) {
  const [activePillarId, setActivePillarId] = useState("architecture");
  const activePillar = pillars.find((p) => p.id === activePillarId) || pillars[0];

  return (
    <section id="what-is-geo" className="py-28 sm:py-36 bg-[#090c0f] text-white border-t border-white/10 relative overflow-hidden">
      
      {/* Background ambient lighting */}
      <div className="pointer-events-none absolute inset-0 -z-10">
        <div className="absolute top-1/2 left-1/4 -translate-y-1/2 size-[650px] rounded-full bg-[#f45d12]/10 blur-[160px]" />
        <div className="absolute bottom-10 right-1/4 size-[550px] rounded-full bg-blue-600/5 blur-[170px]" />
      </div>

      {/* WIDE EXPANSIVE CONTAINER: max-w-[1500px] */}
      <div className="container mx-auto px-4 sm:px-8 lg:px-12 max-w-[1500px]">
        
        {/* Section Header */}
        <div className="max-w-4xl">
          <div className="inline-flex items-center gap-2.5 rounded-full border border-white/15 bg-white/5 px-4 py-2 text-xs font-mono text-[#f45d12]">
            <Globe2 className="size-4 text-[#f45d12]" />
            <span className="font-bold tracking-wider">DAS GEO-PARADIGMA</span>
            <span className="text-white/30">/</span>
            <span className="text-white/80">GENERATIVE ENGINE OPTIMIZATION</span>
          </div>

          <h2 className="mt-6 text-4xl sm:text-6xl lg:text-7xl font-black tracking-tight text-[#e1e0cc] leading-[1.02]">
            Google indexierte Links. <br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#f45d12] via-amber-400 to-[#e1e0cc]">
              LLMs synthetisieren Wahrheit.
            </span>
          </h2>

          <p className="mt-6 text-base sm:text-xl text-white/70 leading-relaxed font-normal max-w-3xl">
            {isDe
              ? "Studierende und Forscher klicken nicht mehr auf 10 blaue Links. Sie befragen Perplexity, ChatGPT und Gemini direkt. Wenn die Studiengänge, Labore und Prüfungsordnungen Ihrer Hochschule nicht für generative RAG-Pipelines strukturiert sind, existieren sie in der KI-Ära nicht."
              : "Students and researchers no longer browse 10 blue links and open 20 tabs. They query Perplexity, ChatGPT, and Gemini directly. If your university's syllabus, labs, and research are not mathematically structured for RAG pipelines, you are invisible."}
          </p>
        </div>

        {/* GEO ETYMOLOGY BANNER: "Gê" (Γῆ) — Earth, Sphere, Space */}
        <div className="mt-12 rounded-3xl border border-[#f45d12]/30 bg-gradient-to-r from-[#f45d12]/15 via-white/[0.03] to-transparent p-6 sm:p-8 relative overflow-hidden backdrop-blur-xl">
          <div className="flex flex-col lg:flex-row items-start lg:items-center justify-between gap-6">
            <div className="flex items-start gap-4">
              <div className="size-12 rounded-2xl bg-[#f45d12]/20 border border-[#f45d12]/40 flex items-center justify-center shrink-0">
                <span className="font-serif text-2xl font-bold text-[#f45d12]">Γῆ</span>
              </div>
              <div>
                <div className="flex items-center gap-3">
                  <h3 className="text-lg sm:text-xl font-black text-[#e1e0cc]">
                    {isDe ? "Die Herkunft von GEO: Aus der Sphäre (Gê / Γῆ)" : "The Origin of GEO: From the Sphere (Gê / Γῆ)"}
                  </h3>
                  <span className="text-[11px] font-mono text-[#f45d12] bg-[#f45d12]/15 px-2.5 py-0.5 rounded-full font-bold">
                    ETYMOLOGIE
                  </span>
                </div>
                <p className="mt-2 text-xs sm:text-sm text-white/75 leading-relaxed max-w-4xl">
                  {isDe
                    ? "„GEO“ stammt aus dem Altgriechischen (Γῆ – Erde, Erdkugel, zusammenhängender Raum). Im 2D-Web ging es beim alten SEO nur um flache Hyperlinks. In der Ära generativer Intelligenz agieren LLMs in einer mehrdimensionalen Wissenssphäre. GEOlyse positioniert Ihre Hochschule in diesem globalen Raum, damit neuronale Systeme Ihre akademische Exzellenz zielgerichtet ansteuern."
                    : "'GEO' originates from Ancient Greek (Γῆ – Earth, globe, spatial sphere). In the 2D web, legacy SEO was merely about flat links. In the generative intelligence era, LLMs navigate a multi-dimensional knowledge sphere. GEOlyse positions your university in this global cognitive space so neural engines cite your campus with precision."}
                </p>
              </div>
            </div>

            <div className="flex items-center gap-6 shrink-0 text-xs font-mono border-t lg:border-t-0 lg:border-l border-white/10 pt-4 lg:pt-0 lg:pl-6 text-white/60">
              <div>
                <p className="text-white/40 uppercase text-[10px]">SEO (1998-2023)</p>
                <p className="text-white font-bold text-sm mt-0.5">2D Flaches Web</p>
              </div>
              <div className="text-[#f45d12] font-bold text-base">➔</div>
              <div>
                <p className="text-[#f45d12] uppercase text-[10px] font-bold">GEO (2024+)</p>
                <p className="text-white font-bold text-sm mt-0.5">3D Wissenssphäre</p>
              </div>
            </div>
          </div>
        </div>

        {/* INTERACTIVE SIDE-BY-SIDE GEO VS SEO COMPARISON HUB */}
        <div className="mt-14 space-y-8">
          
          {/* Navigation Tabs (4 Dimension Pillars) */}
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
            {pillars.map((pillar) => {
              const Icon = pillar.icon;
              const isActive = pillar.id === activePillarId;
              return (
                <button
                  key={pillar.id}
                  type="button"
                  onClick={() => setActivePillarId(pillar.id)}
                  className={cn(
                    "flex flex-col p-4 sm:p-5 rounded-2xl border text-left transition-all cursor-pointer relative overflow-hidden",
                    isActive
                      ? "border-[#f45d12] bg-[#f45d12]/15 shadow-xl shadow-[#f45d12]/10"
                      : "border-white/10 bg-white/[0.02] hover:bg-white/[0.05] hover:border-white/20",
                  )}
                >
                  {isActive && (
                    <div className="absolute top-0 left-0 right-0 h-1 bg-[#f45d12]" />
                  )}
                  <div className="flex items-center justify-between">
                    <Icon className={cn("size-5", isActive ? "text-[#f45d12]" : "text-white/40")} />
                    <span className="text-[10px] font-mono text-white/40 uppercase">Pillar</span>
                  </div>
                  <h4 className="mt-3 text-sm sm:text-base font-bold text-white">
                    {isDe ? pillar.tabTitleDe : pillar.tabTitleEn}
                  </h4>
                  <p className="mt-1 text-xs text-white/60 line-clamp-1">
                    {isDe ? pillar.taglineDe : pillar.taglineEn}
                  </p>
                </button>
              );
            })}
          </div>

          {/* Detailed Side-by-Side Comparison Container */}
          <div className="rounded-3xl border border-white/20 bg-black/75 backdrop-blur-2xl p-6 sm:p-10 shadow-2xl space-y-8">
            
            {/* Top Pillar Header */}
            <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-6 border-b border-white/10 gap-4">
              <div>
                <span className="text-xs font-mono text-[#f45d12] font-semibold tracking-wider uppercase">
                  VERGLEICHS-DIAGNOSE · {activePillar.id.toUpperCase()}
                </span>
                <h3 className="text-2xl sm:text-3xl font-black text-[#e1e0cc] mt-1">
                  {isDe ? activePillar.taglineDe : activePillar.taglineEn}
                </h3>
              </div>
              <span className="text-xs font-mono text-white/50 bg-white/5 px-3 py-1.5 rounded-full border border-white/10 self-start sm:self-auto">
                Klick-Diagnose Aktiv
              </span>
            </div>

            {/* Split Comparison Columns: Legacy SEO vs Generative Engine Optimization */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-stretch">
              
              {/* Left Column: Legacy SEO */}
              <div className="rounded-2xl border border-white/10 bg-white/[0.02] p-6 sm:p-8 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between pb-4 border-b border-white/10">
                    <span className="text-xs font-mono text-white/40 uppercase tracking-wider">ERA 1998 — 2023</span>
                    <span className="text-xs font-mono text-rose-400 bg-rose-500/10 px-2.5 py-1 rounded-full border border-rose-500/20">
                      DEPRECATED
                    </span>
                  </div>

                  <h4 className="mt-5 text-xl sm:text-2xl font-bold text-white/75 line-through decoration-rose-500/60 decoration-2">
                    {isDe ? activePillar.seo.titleDe : activePillar.seo.titleEn}
                  </h4>

                  <ul className="mt-6 space-y-3.5 text-sm text-white/60">
                    {(isDe ? activePillar.seo.pointsDe : activePillar.seo.pointsEn).map((pt, idx) => (
                      <li key={idx} className="flex items-start gap-3">
                        <X className="size-4 shrink-0 text-rose-400 mt-1" />
                        <span>{pt}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="mt-8 pt-4 border-t border-white/10">
                  <pre className="rounded-xl border border-white/10 bg-black/60 p-3.5 font-mono text-xs text-rose-400/80 overflow-x-auto whitespace-pre-wrap">
                    {activePillar.seo.sampleCode}
                  </pre>
                  <p className="mt-3 text-xs font-mono text-white/40">
                    {isDe ? activePillar.seo.verdictDe : activePillar.seo.verdictEn}
                  </p>
                </div>
              </div>

              {/* Right Column: Modern GEO */}
              <div className="rounded-2xl border border-[#f45d12]/50 bg-gradient-to-br from-[#f45d12]/15 via-[#f45d12]/5 to-transparent p-6 sm:p-8 flex flex-col justify-between shadow-xl">
                <div>
                  <div className="flex items-center justify-between pb-4 border-b border-white/15">
                    <span className="text-xs font-mono text-[#f45d12] uppercase tracking-wider font-bold">AKTUELL &amp; ZUKUNFT</span>
                    <span className="text-xs font-mono text-emerald-400 bg-emerald-500/15 px-3 py-1 rounded-full border border-emerald-500/30 font-bold">
                      GENERATIVE ENGINE OPTIMIZATION
                    </span>
                  </div>

                  <h4 className="mt-5 text-xl sm:text-2xl font-black text-white">
                    {isDe ? activePillar.geo.titleDe : activePillar.geo.titleEn}
                  </h4>

                  <ul className="mt-6 space-y-3.5 text-sm sm:text-[15px] text-white/90">
                    {(isDe ? activePillar.geo.pointsDe : activePillar.geo.pointsEn).map((pt, idx) => (
                      <li key={idx} className="flex items-start gap-3">
                        <Check className="size-4 shrink-0 text-[#f45d12] mt-1" />
                        <span className="leading-relaxed">{pt}</span>
                      </li>
                    ))}
                  </ul>
                </div>

                <div className="mt-8 pt-4 border-t border-white/15">
                  <pre className="rounded-xl border border-[#f45d12]/30 bg-black/80 p-3.5 font-mono text-xs text-emerald-400 overflow-x-auto whitespace-pre-wrap shadow-inner">
                    {activePillar.geo.sampleCode}
                  </pre>
                  <p className="mt-3 text-xs font-mono text-[#f45d12] font-semibold">
                    {isDe ? activePillar.geo.verdictDe : activePillar.geo.verdictEn}
                  </p>
                </div>
              </div>

            </div>

            {/* Simulated Live Query Execution Display */}
            <div className="rounded-2xl border border-white/15 bg-[#050709] p-5 sm:p-7 space-y-4">
              <div className="flex items-center justify-between text-xs font-mono text-white/50 border-b border-white/10 pb-3">
                <span className="flex items-center gap-2 text-white/80 font-bold">
                  <Terminal className="size-4 text-[#f45d12]" />
                  {isDe ? "LIVE KI-PROMPT SIMULATION" : "LIVE LLM PROMPT SIMULATION"}
                </span>
                <span className="text-emerald-400">STATUS: CITED [1ST RANK]</span>
              </div>

              <div className="text-xs sm:text-sm font-mono text-[#f45d12]">
                {isDe ? activePillar.simulationPromptDe : activePillar.simulationPromptEn}
              </div>

              <div className="rounded-xl border border-white/10 bg-white/[0.02] p-4 text-xs sm:text-sm text-white/90 font-mono leading-relaxed">
                {isDe ? activePillar.simulationOutputDe : activePillar.simulationOutputEn}
              </div>
            </div>

          </div>

        </div>

      </div>

    </section>
  );
}
