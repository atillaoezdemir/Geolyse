import type { Metadata } from "next";
import Link from "next/link";
import {
  ShieldCheck,
  Building2,
  Server,
  FileSearch,
  Scale,
  Lock,
  Cpu,
  CheckCircle2,
  ExternalLink,
  Info,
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
      ? "Datenschutzerklärung"
      : "Privacy Policy",
    description: isDe
      ? "Datenschutzerklärung und Informationen zur Verarbeitung von Hochschul- und Websitedaten des Forschungsprojekts GEOlyse (THWS)."
      : "Privacy policy and data processing disclosure for the GEOlyse academic research project at THWS.",
  };
}

export default async function PrivacyPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  const dict = await getDictionary(locale);
  const isDe = locale === "de";

  const tocItems = [
    { id: "controller", titleDe: "1. Verantwortliche Stelle & THWS", titleEn: "1. Data Controller & THWS" },
    { id: "legal-basis", titleDe: "2. Rechtsgrundlagen (Art. 6 DSGVO)", titleEn: "2. Legal Bases (Art. 6 GDPR)" },
    { id: "server-logs", titleDe: "3. Server-Logs & Zugriffsdaten", titleEn: "3. Server Logs & Telemetry" },
    { id: "crawling", titleDe: "4. Web-Crawling & Campusdaten", titleEn: "4. Web Crawling & Public Data" },
    { id: "llm-processing", titleDe: "5. LLM-Evaluation (Gemini Enterprise)", titleEn: "5. LLM Evaluation & Gemini API" },
    { id: "cookies", titleDe: "6. Cookies & Sitzungsverwaltung", titleEn: "6. Cookies & Session Storage" },
    { id: "rights", titleDe: "7. Betroffenenrechte (Art. 15–21)", titleEn: "7. Data Subject Rights (GDPR)" },
    { id: "security", titleDe: "8. Technische Maßnahmen & TLS", titleEn: "8. Security Measures & TLS" },
  ];

  return (
    <div className="min-h-screen bg-[#f8fafc] text-slate-900 dark:bg-[#050709] dark:text-[#e1e0cc] antialiased selection:bg-[#f45d12]/30 selection:text-[#f45d12] dark:selection:text-white flex flex-col justify-between relative transition-colors">
      {/* Floating Global Navbar with Dynamic Page Title */}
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
            <ShieldCheck className="size-3.5" />
            <span>{isDe ? "DATENSCHUTZ & DSGVO-KONFORMITÄT" : "DATA PRIVACY & GDPR COMPLIANCE"}</span>
          </div>

          <h1 className="text-3xl sm:text-5xl lg:text-6xl font-black tracking-tight text-slate-900 dark:text-white leading-[1.1]">
            {isDe ? "Datenschutzerklärung" : "Privacy Policy"}
          </h1>

          <p className="mt-4 text-base sm:text-lg text-slate-600 dark:text-white/65 leading-relaxed">
            {isDe
              ? "Umfassende Information über Art, Umfang und Zweck der Verarbeitung personenbezogener Daten im Rahmen der Forschungsplattform GEOlyse an der Technischen Hochschule Würzburg-Schweinfurt (THWS)."
              : "Comprehensive disclosure on the scope, purpose, and processing of personal data within the GEOlyse academic research initiative at the Technical University of Applied Sciences Würzburg-Schweinfurt (THWS)."}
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

            {/* Institutional Summary Card */}
            <div className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-700 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/95 dark:text-white/70 p-6 sm:p-7 space-y-4 text-xs transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-[#f45d12]/15 border border-[#f45d12]/30 flex items-center justify-center text-[#f45d12]">
                  <Building2 className="size-5" />
                </div>
                <div>
                  <p className="font-bold text-slate-900 dark:text-white text-sm">THWS Würzburg</p>
                  <p className="text-slate-500 dark:text-white/50 text-[11px]">Körperschaft des öffentlichen Rechts</p>
                </div>
              </div>

              <div className="pt-2 border-t border-slate-200/80 dark:border-white/10 space-y-2 text-[11px]">
                <p><span className="text-slate-500 dark:text-white/40">Fakultät:</span> <span className="text-slate-800 dark:text-white">Informatik &amp; Wirtschaftsinformatik</span></p>
                <p><span className="text-slate-500 dark:text-white/40">Projekt:</span> <span className="text-slate-800 dark:text-white">GEOlyse Research Prototype</span></p>
                <p><span className="text-slate-500 dark:text-white/40">E-Mail:</span> <span className="text-slate-900 dark:text-white font-mono font-semibold">thws@geolyse.site</span></p>
                <p><span className="text-slate-500 dark:text-white/40">Standort:</span> <span className="text-slate-800 dark:text-white">Münzstraße 12, 97070 Würzburg</span></p>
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
            
            {/* Section 1: Controller */}
            <section id="controller" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-slate-100 border border-slate-200 flex items-center justify-center text-[#f45d12] dark:bg-white/5 dark:border-white/10">
                  <Building2 className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "1. Verantwortliche Stelle & THWS Einbindung" : "1. Data Controller & Institutional Attribution"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Art. 4 Nr. 7 DSGVO</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-4 leading-relaxed">
                <p>
                  {isDe
                    ? "Verantwortlicher im Sinne der Datenschutz-Grundverordnung (DSGVO) sowie sonstiger in den Mitgliedstaaten der Europäischen Union geltenden Datenschutzgesetze ist:"
                    : "The data controller within the meaning of the General Data Protection Regulation (GDPR) and other applicable privacy regulations across the European Union is:"}
                </p>

                <div className="rounded-2xl border border-slate-200/80 bg-slate-50 p-5 font-mono text-xs text-slate-700 dark:border-white/10 dark:bg-black/50 dark:text-white/85 space-y-1.5">
                  <p className="font-bold text-slate-900 dark:text-white text-sm">Forschungsprojekt GEOlyse</p>
                  <p>Technische Hochschule Würzburg-Schweinfurt (THWS)</p>
                  <p>Fakultät für Informatik und Wirtschaftsinformatik</p>
                  <p>Münzstraße 12, 97070 Würzburg, Deutschland</p>
                  <p className="text-[#f45d12] font-semibold pt-1">Projekt-Kontakt: thws@geolyse.site</p>
                  <p className="text-slate-500 dark:text-white/50">Webseite: https://geolyse.site</p>
                </div>
              </div>
            </section>

            {/* Section 2: Legal Basis */}
            <section id="legal-basis" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-purple-50 border border-purple-200 flex items-center justify-center text-purple-600 dark:bg-white/5 dark:border-white/10 dark:text-purple-400">
                  <Scale className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "2. Rechtsgrundlagen der Verarbeitung" : "2. Legal Bases for Data Processing"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Art. 6 Abs. 1 DSGVO</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-4 leading-relaxed">
                <p>
                  {isDe
                    ? "Die Verarbeitung von Daten auf dieser Plattform stützt sich auf folgende rechtliche Grundlagen:"
                    : "The processing of information on this academic platform rests upon the following statutory grounds:"}
                </p>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="rounded-2xl border border-slate-200/80 bg-slate-50/90 dark:border-white/10 dark:bg-black/40 p-4 space-y-2">
                    <span className="text-xs font-mono font-bold text-purple-600 dark:text-purple-400">Art. 6 Abs. 1 lit. f DSGVO</span>
                    <h3 className="font-bold text-slate-900 dark:text-white text-sm">Berechtigtes Interesse</h3>
                    <p className="text-xs text-slate-600 dark:text-white/60 leading-relaxed">
                      {isDe
                        ? "Sicherstellung der technischen Betriebsstabilität, Systemintegrität und Abwehr missbräuchlicher Zugriffsversuche."
                        : "Ensuring platform stability, technical diagnostics, and defending against unauthorized intrusion."}
                    </p>
                  </div>

                  <div className="rounded-2xl border border-slate-200/80 bg-slate-50/90 dark:border-white/10 dark:bg-black/40 p-4 space-y-2">
                    <span className="text-xs font-mono font-bold text-purple-600 dark:text-purple-400">Art. 6 Abs. 1 lit. e DSGVO</span>
                    <h3 className="font-bold text-slate-900 dark:text-white text-sm">Wissenschaftliche Forschung</h3>
                    <p className="text-xs text-slate-600 dark:text-white/60 leading-relaxed">
                      {isDe
                        ? "Wahrnehmung von Aufgaben im öffentlichen Interesse zur Förderung universitärer Forschung und Bildungsinnovation."
                        : "Execution of tasks in the public interest advancing academic research, higher education visibility, and open science."}
                    </p>
                  </div>
                </div>
              </div>
            </section>

            {/* Section 3: Server Logs */}
            <section id="server-logs" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-blue-50 border border-blue-200 flex items-center justify-center text-blue-600 dark:bg-white/5 dark:border-white/10 dark:text-blue-400">
                  <Server className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "3. Erfassung von Server-Logs & Zugriffsdaten" : "3. Server Log Telemetry & Diagnostic Data"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Infrastruktur &amp; Übertragung</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Bei jedem Aufruf dieser Website erfasst unser Hosting-Cluster automatisch technische Verbindungsinformationen, die Ihr Browser übermittelt:"
                    : "Whenever accessing this application, our server nodes automatically record transmission parameters provided by your user agent:"}
                </p>

                <ul className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs font-mono text-slate-700 dark:text-white/70">
                  <li className="flex items-center gap-2 rounded-xl bg-slate-50 p-2.5 border border-slate-200/80 dark:bg-white/5 dark:border-white/10">
                    <CheckCircle2 className="size-3.5 text-blue-500 dark:text-blue-400 shrink-0" />
                    <span>Anonymisierte IP-Adresse</span>
                  </li>
                  <li className="flex items-center gap-2 rounded-xl bg-slate-50 p-2.5 border border-slate-200/80 dark:bg-white/5 dark:border-white/10">
                    <CheckCircle2 className="size-3.5 text-blue-500 dark:text-blue-400 shrink-0" />
                    <span>Datum, Uhrzeit &amp; Zeitzone</span>
                  </li>
                  <li className="flex items-center gap-2 rounded-xl bg-slate-50 p-2.5 border border-slate-200/80 dark:bg-white/5 dark:border-white/10">
                    <CheckCircle2 className="size-3.5 text-blue-500 dark:text-blue-400 shrink-0" />
                    <span>HTTP-Statuscode &amp; Datenmenge</span>
                  </li>
                  <li className="flex items-center gap-2 rounded-xl bg-slate-50 p-2.5 border border-slate-200/80 dark:bg-white/5 dark:border-white/10">
                    <CheckCircle2 className="size-3.5 text-blue-500 dark:text-blue-400 shrink-0" />
                    <span>Browsertyp, Version &amp; OS</span>
                  </li>
                </ul>

                <p className="text-xs text-slate-500 dark:text-white/60 pt-2">
                  {isDe
                    ? "Diese Daten werden nicht mit anderen Datenquellen zusammengeführt. Die Speicherdauer beträgt maximal 14 Tage, wonach eine automatische Löschung erfolgt."
                    : "These logs are never combined with personal customer records. Retained for diagnostic purposes for a maximum of 14 days before automatic rotation."}
                </p>
              </div>
            </section>

            {/* Section 4: Web Crawling */}
            <section id="crawling" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-emerald-50 border border-emerald-200 flex items-center justify-center text-emerald-600 dark:bg-white/5 dark:border-white/10 dark:text-emerald-400">
                  <FileSearch className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "4. Web-Crawling öffentlich zugänglicher Campusdaten" : "4. Web Crawling of Public Educational Data"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Prefect 2 Pipeline Architecture</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Der automatisierte GEOlyse-Crawler verarbeitet ausschließlich öffentlich publizierte Webseiten, Modulbeschreibungen, Sitemaps und PDF-Handbücher von Hochschulen. Das Ziel ist die Evaluierung und Verbesserung der Zitierfähigkeit für generative KI-Systeme."
                    : "The autonomous GEOlyse crawler analyzes solely publicly published web pages, modular brochures, sitemaps, and PDF curricula from universities to quantify and improve AI visibility."}
                </p>
                <div className="rounded-2xl border border-emerald-300 bg-emerald-50/80 p-4 text-xs text-emerald-900 dark:border-emerald-500/25 dark:bg-emerald-500/10 dark:text-emerald-200 space-y-1.5">
                  <p className="font-bold flex items-center gap-2 text-emerald-700 dark:text-emerald-400">
                    <Info className="size-4" />
                    <span>Ausschluss privater Personendaten</span>
                  </p>
                  <p className="leading-relaxed">
                    {isDe
                      ? "Es werden zu keinem Zeitpunkt geschützte Studierendendaten, Notenspiegel, Benutzerkonten oder interne Verwaltungsakten erfasst oder gespeichert."
                      : "Under no circumstances are protected student records, transcripts, internal accounts, or administrative files crawled or persisted."}
                  </p>
                </div>
              </div>
            </section>

            {/* Section 5: Gemini Enterprise & Zero Retention */}
            <section id="llm-processing" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-purple-50 border border-purple-200 flex items-center justify-center text-purple-600 dark:bg-white/5 dark:border-white/10 dark:text-purple-400">
                  <Cpu className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "5. LLM-Evaluation (Google Gemini Enterprise)" : "5. LLM Synthesis & Google Gemini Pipeline"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Zero Data Retention Agreement</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Zur Messung der Zitationswahrscheinlichkeit und zur Synthese von Wissensgraphen setzt GEOlyse primär auf die Google Gemini Enterprise API. Die Verarbeitung erfolgt nach strengen akademischen Vereinbarungen:"
                    : "To calculate generative citation recall and synthesize structured entity graphs, GEOlyse interfaces primarily with Google Gemini Enterprise API under enterprise academic terms:"}
                </p>

                <ul className="space-y-2 text-xs text-slate-700 dark:text-white/70">
                  <li className="flex items-start gap-2.5">
                    <CheckCircle2 className="size-4 text-purple-600 dark:text-purple-400 shrink-0 mt-0.5" />
                    <span><strong>Kein Modell-Training:</strong> Übermittelte Studieninhalte werden von Google nicht zum Training öffentlicher Basismodelle verwendet.</span>
                  </li>
                  <li className="flex items-start gap-2.5">
                    <CheckCircle2 className="size-4 text-purple-600 dark:text-purple-400 shrink-0 mt-0.5" />
                    <span><strong>Zero Data Retention:</strong> Prompts und Antworten werden nach Auswertung des Scores temporär verworfen und nicht dauerhaft protokolliert.</span>
                  </li>
                </ul>
              </div>
            </section>

            {/* Section 6: Cookies */}
            <section id="cookies" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-amber-50 border border-amber-200 flex items-center justify-center text-amber-600 dark:bg-white/5 dark:border-white/10 dark:text-amber-400">
                  <Lock className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "6. Cookies & Sitzungsverwaltung" : "6. Cookies & Session Storage"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Keine Third-Party Tracking-Cookies</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Wir setzen ausschließlich technisch notwendige Cookies ein (z. B. Authentifizierungs-Token im sicheren HttpOnly-Modus und Theme-Präferenzen). Es finden keine Aktivitäten zur Profilerstellung oder werblichen Verfolgung über Webseitengrenzen hinweg statt."
                    : "We exclusively employ strictly necessary functional cookies (e.g., secure HttpOnly authentication tokens and theme persistence). No tracking cookies or commercial ad beacons are loaded."}
                </p>
              </div>
            </section>

            {/* Section 7: Rights */}
            <section id="rights" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-slate-100 border border-slate-200 flex items-center justify-center text-[#f45d12] dark:bg-white/5 dark:border-white/10">
                  <Scale className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "7. Betroffenenrechte nach Art. 15–21 DSGVO" : "7. Your Rights Under GDPR"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Auskunft, Berichtigung &amp; Beschwerde</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Sie haben das Recht auf Auskunft (Art. 15), Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung der Verarbeitung (Art. 18), Datenübertragbarkeit (Art. 20) und Widerspruch (Art. 21). Zudem besteht ein Beschwerderecht bei der zuständigen Aufsichtsbehörde (Bayerisches Landesamt für Datenschutzaufsicht - BayLDA)."
                    : "You maintain statutory rights of access (Art. 15), rectification (Art. 16), erasure (Art. 17), restriction (Art. 18), data portability (Art. 20), and objection (Art. 21). You also have the right to lodge a complaint with the Bavarian supervisory authority (BayLDA)."}
                </p>
                <p>
                  {isDe
                    ? "Für Anfragen zur Ausübung Ihrer Rechte wenden Sie sich direkt an: thws@geolyse.site"
                    : "To exercise any of these rights, contact us directly at: thws@geolyse.site"}
                </p>
              </div>
            </section>

            {/* Section 8: Security */}
            <section id="security" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-emerald-50 border border-emerald-200 flex items-center justify-center text-emerald-600 dark:bg-white/5 dark:border-white/10 dark:text-emerald-400">
                  <ShieldCheck className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "8. Technische Maßnahmen & TLS-Verschlüsselung" : "8. Security Measures & Encryption"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">TLS 1.3 Standard</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Die Übertragung sämtlicher Daten zwischen Ihrem Browser und den Servern erfolgt über zeitgemäße TLS 1.3 Transportverschlüsselung. Unsere Infrastruktur unterliegt regelmäßigen Sicherheitsaudits."
                    : "All data exchanged between client browsers and server instances is encrypted using modern TLS 1.3 standards. Our infrastructure undergoes continuous audit and vulnerability reviews."}
                </p>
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
