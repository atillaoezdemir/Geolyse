import type { Metadata } from "next";
import Link from "next/link";
import {
  FileText,
  Building2,
  Cpu,
  Globe,
  AlertTriangle,
  Scale,
  ShieldCheck,
  CheckCircle2,
  ExternalLink,
  Info,
  Terminal,
  Zap,
} from "lucide-react";
import { LandingNavbar } from "@/components/landing/landing-navbar";
import { LandingFooter } from "@/components/landing/landing-footer";
import { getDictionary } from "@/lib/get-dictionary";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale } = await params;
  const isDe = locale === "de";

  return {
    title: isDe
      ? "Nutzungsbedingungen"
      : "Terms of Service",
    description: isDe
      ? "Allgemeine Nutzungsbedingungen, Crawling-Richtlinien und wissenschaftliche Rahmenbedingungen des Forschungsprojekts GEOlyse (THWS)."
      : "Terms of service, crawling policies, and academic research conditions for the GEOlyse platform at THWS Würzburg-Schweinfurt.",
  };
}

export default async function TermsPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  const dict = await getDictionary(locale);
  const isDe = locale === "de";

  const tocItems = [
    { id: "scope", titleDe: "1. Geltungsbereich & Wissenschaft", titleEn: "1. Scope & Research Mission" },
    { id: "prototype", titleDe: "2. Prototypen-Status & SLA", titleEn: "2. Prototype Status & Availability" },
    { id: "crawling-policy", titleDe: "3. Crawling & Fair-Use-Policy", titleEn: "3. Crawling & Fair-Use Policy" },
    { id: "ip", titleDe: "4. Geistiges Eigentum & GEO-Score", titleEn: "4. Intellectual Property & Score" },
    { id: "llm-disclaimer", titleDe: "5. Haftungsausschluss für KI", titleEn: "5. AI & LLM Output Disclaimer" },
    { id: "user-obligations", titleDe: "6. Pflichten der Nutzer", titleEn: "6. User Obligations & Security" },
    { id: "jurisdiction", titleDe: "7. Anwendbares Recht & Kontakt", titleEn: "7. Governing Law & Contact" },
  ];

  return (
    <div className="min-h-screen bg-[#f8fafc] text-slate-900 dark:bg-[#050709] dark:text-[#e1e0cc] antialiased selection:bg-[#f45d12]/30 selection:text-[#f45d12] dark:selection:text-white flex flex-col justify-between relative transition-colors">
      {/* Floating Global Navbar with Dynamic Page Title Badge */}
      <LandingNavbar locale={locale} isDe={isDe} />

      {/* Subtle Background Lighting */}
      <div className="pointer-events-none absolute inset-0 -z-10 flex justify-center">
        <div className="h-[500px] w-[1000px] rounded-full bg-[#f45d12]/5 blur-[180px]" />
      </div>

      {/* Expansive Wide Container */}
      <main className="container mx-auto max-w-[1400px] px-4 sm:px-6 lg:px-12 pt-28 sm:pt-36 pb-20 sm:pb-28">
        
        {/* Page Hero Header */}
        <div className="max-w-4xl mb-12 sm:mb-16">
          <div className="inline-flex items-center gap-2 rounded-full border border-slate-300/80 bg-white/90 px-3.5 py-1 text-xs font-mono text-[#f45d12] mb-4 shadow-xs dark:border-white/15 dark:bg-white/5">
            <FileText className="size-3.5" />
            <span>{isDe ? "NUTZUNGSBEDINGUNGEN & FORSCHUNGSRICHTLINIEN" : "TERMS OF SERVICE & RESEARCH FRAMEWORK"}</span>
          </div>

          <h1 className="text-3xl sm:text-5xl lg:text-6xl font-black tracking-tight text-slate-900 dark:text-white leading-[1.1]">
            {isDe ? "Allgemeine Nutzungsbedingungen" : "Terms of Service"}
          </h1>

          <p className="mt-4 text-base sm:text-lg text-slate-600 dark:text-white/65 leading-relaxed">
            {isDe
              ? "Rechtliche Rahmenbedingungen, Nutzungsrichtlinien und ethische Richtlinien für die Nutzung der wissenschaftlichen Analyseplattform GEOlyse an der Technischen Hochschule Würzburg-Schweinfurt (THWS)."
              : "Legal guidelines, acceptable use policies, and ethical research frameworks governing the GEOlyse benchmark platform at the Technical University of Applied Sciences Würzburg-Schweinfurt (THWS)."}
          </p>
        </div>

        {/* Wide 2-Column Grid: Left Sticky TOC / Quick Info + Right Deep Content */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-start">
          
          {/* Left Column: Sticky Index & Institutional Card (Spans 4 cols on lg) */}
          <aside className="lg:col-span-4 space-y-6 lg:sticky lg:top-24">
            {/* Quick Navigation Card */}
            <div className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-900 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/95 dark:text-white p-6 sm:p-7 transition-colors">
              <h2 className="text-xs font-mono uppercase tracking-widest text-[#f45d12] font-bold mb-4">
                {isDe ? "INHALTSVERZEICHNIS" : "TABLE OF CONTENTS"}
              </h2>
              <nav className="space-y-2">
                {tocItems.map((item) => (
                  <a
                    key={item.id}
                    href={`#${item.id}`}
                    className="block text-xs sm:text-sm text-slate-600 hover:text-slate-900 hover:translate-x-1 transition-all py-1 border-l border-slate-200 pl-3 hover:border-[#f45d12] dark:text-white/60 dark:hover:text-white dark:border-white/10 dark:hover:border-[#f45d12]"
                  >
                    {isDe ? item.titleDe : item.titleEn}
                  </a>
                ))}
              </nav>
            </div>

            {/* Prototype & Governance Badge */}
            <div className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-700 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/95 dark:text-white/70 p-6 sm:p-7 space-y-4 text-xs transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-amber-500/15 border border-amber-500/30 flex items-center justify-center text-amber-500 dark:text-amber-400">
                  <AlertTriangle className="size-5" />
                </div>
                <div>
                  <p className="font-bold text-slate-900 dark:text-white text-sm">{isDe ? "Akademischer Prototyp" : "Academic Prototype"}</p>
                  <p className="text-slate-500 dark:text-white/50 text-[11px]">THWS Research Initiative v1.0</p>
                </div>
              </div>

              <div className="pt-2 border-t border-slate-200/80 dark:border-white/10 space-y-2 text-[11px]">
                <p><span className="text-slate-500 dark:text-white/40">{isDe ? "Forschung:" : "Research:"}</span> <span className="text-slate-800 dark:text-white">Generative Engine Optimization (GEO)</span></p>
                <p><span className="text-slate-500 dark:text-white/40">{isDe ? "Status:" : "Status:"}</span> <span className="text-slate-800 dark:text-white">Pre-Release / Academic Testing</span></p>
                <p><span className="text-slate-500 dark:text-white/40">E-Mail:</span> <span className="text-slate-900 dark:text-white font-mono font-semibold">thws@geolyse.site</span></p>
                <p><span className="text-slate-500 dark:text-white/40">{isDe ? "Standort:" : "Location:"}</span> <span className="text-slate-800 dark:text-white">Würzburg, Deutschland</span></p>
              </div>

              <div className="pt-2">
                <Link
                  href={`/${locale}`}
                  className="inline-flex items-center gap-1.5 text-xs text-[#f45d12] hover:text-[#ff792a] font-semibold"
                >
                  <span>{isDe ? "Zurück zur Startseite" : "Back to Home"}</span>
                  <ExternalLink className="size-3" />
                </Link>
              </div>
            </div>
          </aside>

          {/* Right Column: Deep & Detailed Sections (Spans 8 cols on lg) */}
          <div className="lg:col-span-8 space-y-8">
            
            {/* Section 1: Scope */}
            <section id="scope" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-slate-100 border border-slate-200 flex items-center justify-center text-[#f45d12] dark:bg-white/5 dark:border-white/10">
                  <Building2 className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "1. Geltungsbereich & Wissenschaftlicher Zweck" : "1. Scope & Research Mission"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Art. 5 Abs. 3 GG (Wissenschaftsfreiheit)</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-4 leading-relaxed">
                <p>
                  {isDe
                    ? "GEOlyse ist ein an der Technischen Hochschule Würzburg-Schweinfurt (THWS) in der Fakultät für Informatik und Wirtschaftsinformatik entwickeltes Hochschul-Forschungsprojekt. Zweck der Plattform ist die quantitative Erforschung, Diagnose und Optimierung von Hochschulinhalten für generative KI-Suchmaschinen (Generative Engine Optimization)."
                    : "GEOlyse is an academic research platform developed at the Faculty of Computer Science and Business Informatics of the Technical University of Applied Sciences Würzburg-Schweinfurt (THWS). The mission is the quantitative study, benchmarking, and optimization of academic web domains for generative AI search engines."}
                </p>
                <p>
                  {isDe
                    ? "Die Nutzung der Plattform richtet sich primär an Hochschulangehörige, Bildungsforscher, Webadministratoren von Bildungsreinrichtungen und Studierende zu Lehr- und Demonstrationszwecken. Eine kommerzielle Verwertung oder der Weiterverkauf von Analyseergebnissen ohne vorherige schriftliche Zustimmung ist unzulässig."
                    : "Access to the platform is designated for university staff, educational researchers, campus webmasters, and students for study, benchmarking, and demonstration purposes. Commercial resale or exploitation of audit findings without express written authorization is prohibited."}
                </p>
              </div>
            </section>

            {/* Section 2: Prototype Status */}
            <section id="prototype" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-amber-50 border border-amber-200 flex items-center justify-center text-amber-500 dark:bg-white/5 dark:border-white/10 dark:text-amber-400">
                  <AlertTriangle className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "2. Prototypen-Status & Verfügbarkeitsausschluss (SLA)" : "2. Prototype Status & Service Availability"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Wissenschaftlicher Entwicklungsbetrieb</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Die Plattform wird im Status eines wissenschaftlichen Prototyps (Alpha/Beta) bereitgestellt. Aus diesem Grund gilt:"
                    : "The platform operates as an experimental university research prototype. Consequently:"}
                </p>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
                  <div className="rounded-2xl border border-slate-200/80 bg-slate-50/90 dark:border-white/10 dark:bg-black/40 p-4 space-y-2">
                    <span className="text-xs font-mono font-bold text-amber-600 dark:text-amber-400">{isDe ? "Keine SLA-Garantie" : "No SLA Guarantee"}</span>
                    <p className="text-xs text-slate-600 dark:text-white/60 leading-relaxed">
                      {isDe
                        ? "Es besteht kein Anspruch auf kontinuierliche Verfügbarkeit, bestimmte Reaktionszeiten oder ununterbrochene Erreichbarkeit der Pipeline-Dienste."
                        : "There is no legal entitlement to uninterrupted uptime, guaranteed server latency, or continuous flow pipeline execution."}
                    </p>
                  </div>

                  <div className="rounded-2xl border border-slate-200/80 bg-slate-50/90 dark:border-white/10 dark:bg-black/40 p-4 space-y-2">
                    <span className="text-xs font-mono font-bold text-amber-600 dark:text-amber-400">{isDe ? "Dynamische Weiterentwicklung" : "Continuous Iteration"}</span>
                    <p className="text-xs text-slate-600 dark:text-white/60 leading-relaxed">
                      {isDe
                        ? "Funktionen, Metriken und Algorithmen können im Zuge neuer Forschungsergebnisse und Sprachmodell-Generationen jederzeit modifiziert werden."
                        : "Features, diagnostic heuristics, and scoring weights may be iteratively modified to reflect modern AI research breakthroughs."}
                    </p>
                  </div>
                </div>
              </div>
            </section>

            {/* Section 3: Crawling & Fair-Use */}
            <section id="crawling-policy" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-emerald-50 border border-emerald-200 flex items-center justify-center text-emerald-600 dark:bg-white/5 dark:border-white/10 dark:text-emerald-400">
                  <Globe className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "3. Web-Crawling & Fair-Use-Richtlinien" : "3. Crawling Ethics & Fair-Use Policies"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Prefect 2 Pipeline &amp; RFC 9309</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-4 leading-relaxed">
                <p>
                  {isDe
                    ? "Der integrierte GEOlyse-Crawler arbeitet nach strengen ethischen und technischen 'Politeness'-Prinzipien:"
                    : "The integrated GEOlyse extraction crawler strictly complies with respectful internet crawling standards:"}
                </p>

                <ul className="space-y-2.5 text-xs text-slate-700 dark:text-white/80">
                  <li className="flex items-start gap-2.5 rounded-xl bg-slate-50 p-3 border border-slate-200/80 dark:bg-white/5 dark:border-white/10">
                    <CheckCircle2 className="size-4 text-emerald-500 dark:text-emerald-400 shrink-0 mt-0.5" />
                    <span><strong>Robots.txt-Respektierung:</strong> Der Crawler befolgt automatisierte Ausschlussanweisungen (RFC 9309) auf Zielservern ausnahmslos.</span>
                  </li>
                  <li className="flex items-start gap-2.5 rounded-xl bg-slate-50 p-3 border border-slate-200/80 dark:bg-white/5 dark:border-white/10">
                    <CheckCircle2 className="size-4 text-emerald-500 dark:text-emerald-400 shrink-0 mt-0.5" />
                    <span><strong>Schonende Ratenbegrenzung:</strong> Anfragen an einzelne Domains werden strikt gedrosselt (max. 2 synchrone Requests, Backoff-Verfahren), um Überlastungen zu verhindern.</span>
                  </li>
                  <li className="flex items-start gap-2.5 rounded-xl bg-slate-50 p-3 border border-slate-200/80 dark:bg-white/5 dark:border-white/10">
                    <CheckCircle2 className="size-4 text-emerald-500 dark:text-emerald-400 shrink-0 mt-0.5" />
                    <span><strong>Transparenter User-Agent:</strong> Der Crawler identifiziert sich stets wahrheitsgemäß über den HTTP-Header <code>GEOlyse-Bot/1.0 (+https://geolyse.site)</code>.</span>
                  </li>
                </ul>

                <div className="rounded-2xl border border-slate-200/80 bg-slate-50 p-4 text-xs text-slate-700 dark:border-white/10 dark:bg-black/50 dark:text-white/70">
                  <p className="text-slate-900 dark:text-white font-semibold mb-1 flex items-center gap-1.5">
                    <Terminal className="size-3.5 text-[#f45d12]" />
                    <span>{isDe ? "Opt-Out für Webmaster:" : "Webmaster Opt-Out:"}</span>
                  </p>
                  <p>
                    {isDe
                      ? "Möchten Sie als Administrator eine Domain von zukünftigen GEOlyse-Audits ausschließen, reicht ein Eintrag in Ihrer robots.txt ('Disallow: /' für 'User-agent: GEOlyse-Bot') oder eine formlose Mitteilung an thws@geolyse.site."
                      : "Campus administrators wishing to exempt their web domains from GEOlyse audits can add 'Disallow: /' for 'User-agent: GEOlyse-Bot' to their robots.txt or email thws@geolyse.site."}
                  </p>
                </div>
              </div>
            </section>

            {/* Section 4: IP & Scoring */}
            <section id="ip" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-purple-50 border border-purple-200 flex items-center justify-center text-purple-600 dark:bg-white/5 dark:border-white/10 dark:text-purple-400">
                  <Cpu className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "4. Geistiges Eigentum & GEO-Score-Methodik" : "4. Intellectual Property & Scoring Metrics"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Urheberrecht THWS Würzburg</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Die Softwarearchitektur, der GEO-Indexierungsalgorithmus, das semantische Graph-Modell sowie die Benutzeroberfläche unterliegen dem Schutz des deutschen Urheberrechtsgesetzes (UrhG). Alle Rechte verbleiben bei den Autoren und der THWS."
                    : "The software architecture, GEO indexing engine, semantic entity knowledge graph schemas, and interface designs are protected under German copyright law. All rights remain reserved to the project authors and THWS."}
                </p>
                <p>
                  {isDe
                    ? "Aggregierte Benchmarks und vergleichende Zitationsstatistiken dürfen im wissenschaftlichen Kontext mit korrekter Quellenangabe ('GEOlyse Forschungsprojekt, THWS Würzburg') zitiert und verwendet werden."
                    : "Aggregated benchmark reports and comparative citation datasets may be cited in scholarly publications with standard academic attribution ('GEOlyse Research Initiative, THWS Würzburg')."}
                </p>
              </div>
            </section>

            {/* Section 5: AI Output Disclaimer */}
            <section id="llm-disclaimer" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-cyan-50 border border-cyan-200 flex items-center justify-center text-cyan-600 dark:bg-white/5 dark:border-white/10 dark:text-cyan-400">
                  <Scale className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "5. Haftungsausschluss für KI-Antworten & Zitationsrankings" : "5. Disclaimer on Generative AI Outputs & Visibility"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Stochastische Sprachmodelle (Gemini, Perplexity, GPT)</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "GEOlyse analysiert die Sichtbarkeit von Hochschulinhalten gegenüber führenden generativen KI-Engines (primär Google Gemini sowie vergleichend Perplexity, ChatGPT und Claude). Bitte beachten Sie:"
                    : "GEOlyse evaluates university visibility against generative AI engines (primarily Google Gemini along with benchmark evaluations across Perplexity, ChatGPT, and Claude). Please note:"}
                </p>

                <div className="rounded-2xl border border-cyan-300 bg-cyan-50/80 p-4 text-xs text-cyan-900 dark:border-cyan-500/25 dark:bg-cyan-500/10 dark:text-cyan-200 space-y-2">
                  <p className="font-bold flex items-center gap-2 text-cyan-700 dark:text-cyan-400">
                    <Info className="size-4" />
                    <span>{isDe ? "Keine Garantie auf externe KI-Ergebnisse" : "No Guarantee of External AI Ranking"}</span>
                  </p>
                  <p className="leading-relaxed">
                    {isDe
                      ? "Große Sprachmodelle (LLMs) operieren probabilistisch und ändern ihre interne Wissensgewichtung kontinuierlich. Die von GEOlyse errechneten Scores und Empfehlungen stellen wissenschaftliche Schätzungen dar; eine Garantie für konkrete Zitationsplatzierungen in Drittsystemen kann naturgemäß nicht übernommen werden."
                      : "Large Language Models operate non-deterministically with frequent weight adjustments. Scores and recommendations produced by GEOlyse constitute academic estimations; legal guarantees regarding placement within third-party models cannot be made."}
                  </p>
                </div>
              </div>
            </section>

            {/* Section 6: User Obligations */}
            <section id="user-obligations" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-slate-100 border border-slate-200 flex items-center justify-center text-[#f45d12] dark:bg-white/5 dark:border-white/10">
                  <ShieldCheck className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "6. Pflichten der Nutzer & Missbrauchsverbot" : "6. User Obligations & Anti-Abuse Standards"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Sicherheit &amp; Compliance</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Nutzer der GEOlyse-Plattform verpflichten sich zur Einhaltung folgender Grundsätze:"
                    : "Users of the GEOlyse platform commit to the following principles:"}
                </p>

                <ul className="space-y-2 text-xs text-slate-700 dark:text-white/70">
                  <li className="flex items-start gap-2.5">
                    <Zap className="size-4 text-[#f45d12] shrink-0 mt-0.5" />
                    <span>{isDe ? "Keine Durchführung von Denial-of-Service-Angriffen oder automatisierter Skript-Überlastung der Plattform." : "No denial-of-service attacks, stress-testing, or excessive scripted query hammering of API endpoints."}</span>
                  </li>
                  <li className="flex items-start gap-2.5">
                    <Zap className="size-4 text-[#f45d12] shrink-0 mt-0.5" />
                    <span>{isDe ? "Keine Manipulation von Prompts (Prompt-Injections) zur Auslösung missbräuchlichen Verhaltens der angebundenen LLM-Pipelines." : "No adversarial prompt injection designed to compromise evaluation pipelines or bypass safeguards."}</span>
                  </li>
                  <li className="flex items-start gap-2.5">
                    <Zap className="size-4 text-[#f45d12] shrink-0 mt-0.5" />
                    <span>{isDe ? "Kein Scannen von vertraulichen, nicht für die Öffentlichkeit bestimmten internen Campusbereichen." : "No scanning or indexing of authenticated, restricted, or confidential intranet pages."}</span>
                  </li>
                </ul>
              </div>
            </section>

            {/* Section 7: Governing Law */}
            <section id="jurisdiction" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-emerald-50 border border-emerald-200 flex items-center justify-center text-emerald-600 dark:bg-white/5 dark:border-white/10 dark:text-emerald-400">
                  <Scale className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "7. Anwendbares Recht, Gerichtsstand & Kontakt" : "7. Governing Law, Jurisdiction & Contact"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Bundesrepublik Deutschland</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Es gilt das Recht der Bundesrepublik Deutschland. Gerichtsstand für alle Streitigkeiten im Zusammenhang mit dieser Plattform ist, soweit gesetzlich zulässig, Würzburg."
                    : "These terms shall be governed by the laws of the Federal Republic of Germany. To the extent legally permitted, the place of jurisdiction is Würzburg, Germany."}
                </p>
                <div className="rounded-2xl border border-slate-200/80 bg-slate-50 p-4 font-mono text-xs text-slate-700 dark:border-white/10 dark:bg-black/40 dark:text-white/80">
                  <p className="font-bold text-slate-900 dark:text-white mb-1">GEOlyse Research Team</p>
                  <p>E-Mail: <span className="text-[#f45d12] font-semibold">thws@geolyse.site</span></p>
                  <p>Münzstraße 12, 97070 Würzburg, Deutschland</p>
                </div>
              </div>
            </section>

          </div>

        </div>

      </main>

      {/* Footer */}
      <LandingFooter locale={locale} dict={dict.landing} />
    </div>
  );
}

