import type { Metadata } from "next";
import Link from "next/link";
import {
  Building2,
  GraduationCap,
  Mail,
  Globe,
  MapPin,
  Scale,
  ShieldCheck,
  ExternalLink,
  CheckCircle2,
  UserCheck,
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
      ? "Impressum & Projektangaben"
      : "Imprint & Legal Notice",
    description: isDe
      ? "Impressum, gesetzliche Anbieterkennzeichnung (§ 5 TMG / § 18 MStV) und institutionelle Angaben des akademischen Forschungsprojekts GEOlyse (THWS)."
      : "Legal notice, statutory provider identification (§ 5 TMG / § 18 MStV), and academic governance for GEOlyse at THWS Würzburg-Schweinfurt.",
  };
}

export default async function ImprintPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  const dict = await getDictionary(locale);
  const isDe = locale === "de";

  const tocItems = [
    { id: "institution", titleDe: "1. Trägerinstitution (§ 5 TMG)", titleEn: "1. Host Institution (§ 5 TMG)" },
    { id: "representation", titleDe: "2. Vertretung & Aufsichtsbehörde", titleEn: "2. Representation & Supervision" },
    { id: "project-editorial", titleDe: "3. Projektleitung & § 18 MStV", titleEn: "3. Research Lab & Editorial" },
    { id: "contact-channels", titleDe: "4. Kontakt & Kommunikation", titleEn: "4. Contact & Channels" },
    { id: "liability-content", titleDe: "5. Haftung für eigene Inhalte", titleEn: "5. Liability for Content" },
    { id: "liability-links", titleDe: "6. Haftung für externe Links", titleEn: "6. Liability for External Links" },
    { id: "copyright", titleDe: "7. Urheberrecht & Zitierweise", titleEn: "7. Copyright & Academic Citation" },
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
            <GraduationCap className="size-3.5" />
            <span>{isDe ? "IMPRESSUM & INSTITUTIONELLE ANGABEN" : "IMPRINT & INSTITUTIONAL GOVERNANCE"}</span>
          </div>

          <h1 className="text-3xl sm:text-5xl lg:text-6xl font-black tracking-tight text-slate-900 dark:text-white leading-[1.1]">
            {isDe ? "Impressum & Projektangaben" : "Imprint & Legal Notice"}
          </h1>

          <p className="mt-4 text-base sm:text-lg text-slate-600 dark:text-white/65 leading-relaxed">
            {isDe
              ? "Gesetzliche Anbieterkennzeichnung nach § 5 TMG sowie Angaben zur redaktionellen Verantwortung nach § 18 Abs. 2 MStV für das Hochschul-Forschungsprojekt GEOlyse an der Technischen Hochschule Würzburg-Schweinfurt (THWS)."
              : "Statutory provider identification pursuant to § 5 TMG and editorial accountability under § 18(2) MStV for the GEOlyse academic research platform at the Technical University of Applied Sciences Würzburg-Schweinfurt (THWS)."}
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
                <p><span className="text-slate-500 dark:text-white/40">Initiative:</span> <span className="text-slate-800 dark:text-white">Generative Engine Optimization</span></p>
                <p><span className="text-slate-500 dark:text-white/40">E-Mail:</span> <span className="text-slate-900 dark:text-white font-mono font-semibold">thws@geolyse.site</span></p>
                <p><span className="text-slate-500 dark:text-white/40">Campus:</span> <span className="text-slate-800 dark:text-white">Münzstraße 12, 97070 Würzburg</span></p>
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
            
            {/* Section 1: Host Institution */}
            <section id="institution" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-slate-100 border border-slate-200 flex items-center justify-center text-[#f45d12] dark:bg-white/5 dark:border-white/10">
                  <Building2 className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "1. Trägerinstitution & Rechtsform (§ 5 TMG)" : "1. Host Institution & Legal Status (§ 5 TMG)"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Anbieterkennzeichnung</p>
                </div>
              </div>

              <div className="mt-5 grid grid-cols-1 md:grid-cols-2 gap-4 text-sm text-slate-600 dark:text-white/75">
                <div className="rounded-2xl border border-slate-200/80 bg-slate-50/90 dark:border-white/10 dark:bg-black/40 p-5 space-y-2">
                  <p className="text-xs font-mono text-[#f45d12] font-semibold uppercase tracking-wider">
                    {isDe ? "Hochschule" : "University"}
                  </p>
                  <p className="font-bold text-slate-900 dark:text-white text-base">
                    Technische Hochschule Würzburg-Schweinfurt (THWS)
                  </p>
                  <p className="text-slate-600 dark:text-white/60 text-xs">
                    Körperschaft des öffentlichen Rechts mit dem Recht der Selbstverwaltung im Rahmen der Gesetze.
                  </p>
                  <div className="pt-2 text-xs text-slate-500 dark:text-white/60 space-y-1.5">
                    <div className="flex items-center gap-2">
                      <MapPin className="size-3.5 text-slate-400 dark:text-white/40 shrink-0" />
                      <span>Münzstraße 12, 97070 Würzburg, Deutschland</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <Globe className="size-3.5 text-slate-400 dark:text-white/40 shrink-0" />
                      <span>www.thws.de</span>
                    </div>
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-200/80 bg-slate-50/90 dark:border-white/10 dark:bg-black/40 p-5 space-y-2">
                  <p className="text-xs font-mono text-[#f45d12] font-semibold uppercase tracking-wider">
                    {isDe ? "Steuernummer / USt-IdNr." : "VAT / Tax Identification"}
                  </p>
                  <p className="text-xs text-slate-600 dark:text-white/70 leading-relaxed">
                    {isDe
                      ? "Umsatzsteuer-Identifikationsnummer gemäß § 27 a Umsatzsteuergesetz (UStG):"
                      : "VAT identification number pursuant to § 27 a of the German VAT Act (UStG):"}
                  </p>
                  <p className="font-mono text-sm font-bold text-slate-900 dark:text-white">DE 134185790</p>
                  <p className="text-[11px] text-slate-500 dark:text-white/50 pt-1">
                    {isDe
                      ? "Die THWS nimmt Aufgaben der wissenschaftlichen Forschung und Lehre im öffentlichen Auftrag wahr."
                      : "THWS executes public academic missions in higher education and research."}
                  </p>
                </div>
              </div>
            </section>

            {/* Section 2: Representation & Supervision */}
            <section id="representation" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-purple-50 border border-purple-200 flex items-center justify-center text-purple-600 dark:bg-white/5 dark:border-white/10 dark:text-purple-400">
                  <UserCheck className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "2. Gesetzliche Vertretung & Aufsichtsbehörde" : "2. Statutory Representation & Supervisory Authority"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Bayerisches Hochschulinnovationsgesetz (BayHIG)</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-4 leading-relaxed">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div className="rounded-2xl border border-slate-200/80 bg-slate-50/90 dark:border-white/10 dark:bg-black/40 p-4 space-y-2">
                    <span className="text-xs font-mono font-bold text-purple-600 dark:text-purple-400">{isDe ? "Gesetzliche Vertretung" : "Statutory Representation"}</span>
                    <p className="font-bold text-slate-900 dark:text-white text-sm">
                      {isDe ? "Die THWS wird gesetzlich vertreten durch den Präsidenten:" : "THWS is legally represented by its President:"}
                    </p>
                    <p className="text-xs text-slate-600 dark:text-white/70">
                      Prof. Dr. Jean Meyer (Präsident der THWS)
                    </p>
                    <p className="text-[11px] text-slate-500 dark:text-white/50">
                      Münzstraße 12, 97070 Würzburg
                    </p>
                  </div>

                  <div className="rounded-2xl border border-slate-200/80 bg-slate-50/90 dark:border-white/10 dark:bg-black/40 p-4 space-y-2">
                    <span className="text-xs font-mono font-bold text-purple-600 dark:text-purple-400">{isDe ? "Zuständige Aufsichtsbehörde" : "Supervisory Authority"}</span>
                    <p className="font-bold text-slate-900 dark:text-white text-sm">
                      Bayerisches Staatsministerium für Wissenschaft und Kunst
                    </p>
                    <p className="text-xs text-slate-600 dark:text-white/70">
                      Salvatorstraße 2, 80333 München, Deutschland
                    </p>
                    <p className="text-[11px] text-slate-500 dark:text-white/50">
                      www.stmwk.bayern.de
                    </p>
                  </div>
                </div>
              </div>
            </section>

            {/* Section 3: Research Lab & Editorial Responsibility */}
            <section id="project-editorial" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-blue-50 border border-blue-200 flex items-center justify-center text-blue-600 dark:bg-white/5 dark:border-white/10 dark:text-blue-400">
                  <GraduationCap className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "3. Forschungsprojekt GEOlyse & Redaktion (§ 18 MStV)" : "3. Research Initiative & Editorial (§ 18 MStV)"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Fakultät für Informatik und Wirtschaftsinformatik</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-4 leading-relaxed">
                <p>
                  {isDe
                    ? "Verantwortlich für die Konzeption, Softwarearchitektur, algorithmische Umsetzung und redaktionelle Pflege im Sinne des § 18 Abs. 2 Medienstaatsvertrag (MStV):"
                    : "Responsible for system architecture, algorithmic benchmarking, and editorial oversight pursuant to § 18(2) MStV:"}
                </p>

                <div className="rounded-2xl border border-slate-200/80 bg-slate-50 p-5 font-mono text-xs text-slate-700 dark:border-white/10 dark:bg-black/50 dark:text-white/85 space-y-2">
                  <p className="font-bold text-slate-900 dark:text-white text-sm">Forschungsgruppe GEOlyse</p>
                  <p>Fakultät für Informatik und Wirtschaftsinformatik (FIW)</p>
                  <p>Technische Hochschule Würzburg-Schweinfurt</p>
                  <p>Sanderheinrichsleitenweg 20 / Münzstraße 12, 97070 Würzburg</p>
                  <p className="text-[#f45d12] font-semibold pt-1">Projektleitung &amp; Anfragen: thws@geolyse.site</p>
                  <p className="text-slate-500 dark:text-white/50">Online-Portal: https://geolyse.site</p>
                </div>
              </div>
            </section>

            {/* Section 4: Contact */}
            <section id="contact-channels" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-slate-100 border border-slate-200 flex items-center justify-center text-[#f45d12] dark:bg-white/5 dark:border-white/10">
                  <Mail className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "4. Elektronische Kommunikation & Kontakt" : "4. Electronic Communication & Contact Channels"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Schnelle elektronische Kontaktaufnahme</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Für Anfragen zum Forschungsprojekt, Feedback zur GEO-Analyse oder Kooperationsgesuche externer Universitäten:"
                    : "For research inquiries, dataset verification, or collaboration requests from partner institutions:"}
                </p>

                <div className="flex flex-wrap items-center gap-3 pt-1">
                  <a
                    href="mailto:thws@geolyse.site"
                    className="inline-flex items-center gap-2 rounded-xl border border-slate-300/80 bg-slate-50 px-4 py-2.5 text-sm font-mono text-slate-900 hover:border-[#f45d12] hover:bg-[#f45d12]/10 transition-colors dark:border-white/15 dark:bg-white/5 dark:text-white dark:hover:border-[#f45d12] dark:hover:bg-[#f45d12]/10"
                  >
                    <Mail className="size-4 text-[#f45d12]" />
                    <span>thws@geolyse.site</span>
                  </a>
                  <a
                    href="https://geolyse.site"
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-2 rounded-xl border border-slate-300/80 bg-slate-50 px-4 py-2.5 text-sm font-mono text-slate-900 hover:border-[#f45d12] hover:bg-[#f45d12]/10 transition-colors dark:border-white/15 dark:bg-white/5 dark:text-white dark:hover:border-[#f45d12] dark:hover:bg-[#f45d12]/10"
                  >
                    <Globe className="size-4 text-[#f45d12]" />
                    <span>geolyse.site</span>
                  </a>
                </div>
              </div>
            </section>

            {/* Section 5: Liability for Content */}
            <section id="liability-content" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-amber-50 border border-amber-200 flex items-center justify-center text-amber-500 dark:bg-white/5 dark:border-white/10 dark:text-amber-400">
                  <Scale className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "5. Haftung für eigene Inhalte (§ 7 Abs. 1 TMG)" : "5. Liability for Own Content (§ 7(1) TMG)"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Sorgfaltspflichten als Diensteanbieter</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Als Diensteanbieter sind wir gemäß § 7 Abs.1 TMG für eigene Inhalte auf diesen Seiten nach den allgemeinen Gesetzen verantwortlich. Nach §§ 8 bis 10 TMG sind wir als Diensteanbieter jedoch nicht verpflichtet, übermittelte oder gespeicherte fremde Informationen zu überwachen oder nach Umständen zu forschen, die auf eine rechtswidrige Tätigkeit hinweisen."
                    : "As a service provider, we are responsible for our own content on these pages under general statutory law in accordance with § 7(1) TMG. Pursuant to §§ 8 through 10 TMG, however, we are not obligated to monitor transmitted or stored external information or actively investigate circumstances indicating unlawful activity."}
                </p>
                <p>
                  {isDe
                    ? "Verpflichtungen zur Entfernung oder Sperrung der Nutzung von Informationen nach den allgemeinen Gesetzen bleiben hiervon unberührt. Eine diesbezügliche Haftung ist jedoch erst ab dem Zeitpunkt der Kenntnis einer konkreten Rechtsverletzung möglich."
                    : "Obligations to remove or block the use of information under general statutory provisions remain unaffected. Any liability in this respect, however, is only possible from the moment concrete knowledge of a specific infringement is acquired."}
                </p>
              </div>
            </section>

            {/* Section 6: Liability for External Links */}
            <section id="liability-links" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-cyan-50 border border-cyan-200 flex items-center justify-center text-cyan-600 dark:bg-white/5 dark:border-white/10 dark:text-cyan-400">
                  <ExternalLink className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "6. Haftung für externe Links" : "6. Liability for External Links"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Fremde Hochschul- und Webseiteninhalte</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Unser Angebot enthält Verlinkungen zu externen Webseiten Dritter (z. B. untersuchte Universitätsportale, Fachbereichsseiten und Vorlesungsverzeichnisse), auf deren Inhalte wir keinen Einfluss haben. Deshalb können wir für diese fremden Inhalte auch keine Gewähr übernehmen. Für die Inhalte der verlinkten Seiten ist stets der jeweilige Anbieter oder Betreiber der Seiten verantwortlich."
                    : "Our service contains links to external third-party websites (e.g., audited university portals, faculty sites, and course catalogs) over whose content we possess no control. Therefore, we cannot assume liability for these external contents. The respective operator of the linked pages is invariably responsible for their contents."}
                </p>
                <p>
                  {isDe
                    ? "Die verlinkten Seiten wurden zum Zeitpunkt der Verlinkung auf mögliche Rechtsverstöße überprüft. Rechtswidrige Inhalte waren zum Zeitpunkt der Verlinkung nicht erkennbar. Bei Bekanntwerden von Rechtsverletzungen werden wir derartige Links umgehend entfernen."
                    : "Linked pages were checked for potential legal violations at the time of linking. Unlawful contents were not identifiable at that juncture. Upon notification of infractions, we will eliminate such links immediately."}
                </p>
              </div>
            </section>

            {/* Section 7: Copyright & Citation */}
            <section id="copyright" className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-800 shadow-xl dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white/75 p-7 sm:p-9 scroll-mt-28 transition-colors">
              <div className="flex items-center gap-3">
                <div className="size-10 rounded-2xl bg-emerald-50 border border-emerald-200 flex items-center justify-center text-emerald-600 dark:bg-white/5 dark:border-white/10 dark:text-emerald-400">
                  <ShieldCheck className="size-5" />
                </div>
                <div>
                  <h2 className="text-xl font-bold text-slate-900 dark:text-white">
                    {isDe ? "7. Urheberrecht & Wissenschaftliche Zitierweise" : "7. Copyright & Academic Citation Guidelines"}
                  </h2>
                  <p className="text-xs text-slate-500 dark:text-white/50 font-mono mt-0.5">Deutsches Urheberrecht (UrhG)</p>
                </div>
              </div>

              <div className="mt-5 text-sm text-slate-600 dark:text-white/75 space-y-3 leading-relaxed">
                <p>
                  {isDe
                    ? "Die durch die Seitenbetreiber erstellten Inhalte, Quellcodes, Benutzeroberflächen und wissenschaftlichen Visualisierungen auf diesen Seiten unterliegen dem deutschen Urheberrecht. Downloads und Kopien dieser Seite sind nur für den privaten, wissenschaftlichen und nicht-kommerziellen Gebrauch gestattet."
                    : "The contents, source code, UI designs, and academic visualizations created by the site operators are protected under German copyright law. Downloads and reproduction are permitted exclusively for private, scientific, and non-commercial educational use."}
                </p>
                
                <div className="rounded-2xl border border-slate-200/80 bg-slate-50 p-4 text-xs text-slate-700 dark:border-white/10 dark:bg-black/50 dark:text-white/80 space-y-1.5">
                  <p className="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                    <CheckCircle2 className="size-4 text-emerald-500 dark:text-emerald-400" />
                    <span>{isDe ? "Empfohlene wissenschaftliche Zitierweise:" : "Recommended Academic Citation Format:"}</span>
                  </p>
                  <p className="font-mono text-[11px] text-slate-700 dark:text-white/70 bg-white dark:bg-white/5 p-2 rounded-lg border border-slate-200 dark:border-white/10">
                    Forschungsgruppe GEOlyse (2025/2026): GEOlyse – Generative Engine Optimization Framework für Hochschuldomänen. Technische Hochschule Würzburg-Schweinfurt (THWS). Online: https://geolyse.site
                  </p>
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

