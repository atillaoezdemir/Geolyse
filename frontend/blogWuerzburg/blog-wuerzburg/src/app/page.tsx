import Image from "next/image";
import Link from "next/link";
import {
  Grape,
  GraduationCap,
  Landmark,
  Shield,
  TramFront,
} from "lucide-react";

import { EditorialNavbar } from "@/components/ui/editorial-navbar";
import ExpandOnHover from "@/components/ui/expand-cards";
import { GooeyText } from "@/components/ui/gooey-text-morphing";
import StickyScroll from "@/components/ui/sticky-scroll";
import { buttonVariants } from "@/components/ui/button";
import { themes } from "@/lib/themen";

const navItems = [
  { label: "Themen", href: "/themen" },
  { label: "Galerie", href: "/#galerie" },
  { label: "Beitraege", href: "/beitraege" },
  { label: "Admin", href: "/admin" },
];

const highlights = [
  {
    title: "Barockes Erbe",
    description:
      "Die Wuerzburger Residenz setzt als UNESCO-Welterbe den historischen Schwerpunkt der Stadt.",
    icon: Landmark,
  },
  {
    title: "Universitaeres Leben",
    description:
      "JMU und THWS geben Wuerzburg gleichzeitig eine akademische, junge und internationale Praegung.",
    icon: GraduationCap,
  },
  {
    title: "Fraenkische Weinkultur",
    description:
      "Weinberge, Haenge und der Blick auf den Main formen die staedtische Identitaet im Alltag.",
    icon: Grape,
  },
  {
    title: "Mobil in der Innenstadt",
    description:
      "Strassenbahn und Bus halten das Leben im Zentrum fuer Studierende und Bewohner fluessig.",
    icon: TramFront,
  },
];

const categoryPreview = [
  {
    title: "Essen",
    description:
      "Spaeter sammeln wir hier Empfehlungen, Lokale, Cafes und kulinarische Eindruecke aus Wuerzburg.",
  },
  {
    title: "Schule und Studium",
    description:
      "Dieser Bereich wird Beitraege zu JMU, THWS, studentischem Alltag und Lernen in der Stadt aufnehmen.",
  },
  {
    title: "Stadtleben",
    description:
      "Hier entstehen spaeter Beitraege zu Mainufer, Altstadt, Veranstaltungen und alltaeglichen Routinen.",
  },
];

export default function Home() {
  return (
    <main id="top" className="min-h-screen bg-[#f7f0e4] pb-24 text-[#1d140d] md:pb-32">
      <EditorialNavbar
        brand="Journal Platform"
        items={navItems}
        ctaLabel="Redaktion"
        ctaHref="/admin"
      />

      <section className="relative h-[100vh]">
        <div className="sticky top-[88px] h-[calc(100vh-88px)] overflow-hidden md:top-[106px] md:h-[calc(100vh-106px)]">
          <Image
            src="/uploads/Wuerburg_Mainfestung_TourismusWuerzburg.jpg"
            alt="Blick auf Main und Festung Marienberg in Wuerzburg"
            fill
            priority
            className="scale-[1.05] object-cover object-center"
          />
          <div className="absolute inset-0 bg-[linear-gradient(112deg,rgba(10,8,6,0.72)_0%,rgba(24,18,13,0.26)_36%,rgba(247,240,228,0.18)_100%)]" />
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_18%_20%,rgba(244,201,143,0.26)_0%,transparent_26%),radial-gradient(circle_at_72%_18%,rgba(255,255,255,0.16)_0%,transparent_24%),linear-gradient(to_top,rgba(11,8,6,0.42),transparent_36%)]" />
          <div className="absolute -left-20 top-12 h-56 w-56 rounded-full bg-[#f0b86c]/18 blur-3xl" />
          <div className="absolute bottom-10 right-10 h-72 w-72 rounded-full bg-[#d08b43]/14 blur-3xl" />

          <div className="relative mx-auto grid h-full max-w-7xl content-center gap-8 px-4 py-8 md:px-6 lg:grid-cols-[1.08fr_0.92fr] lg:gap-12 lg:py-12">
            <div className="space-y-6">
              <div className="inline-flex rounded-full border border-white/20 bg-white/10 px-4 py-2 text-xs uppercase tracking-[0.35em] text-[#f0d3ab] shadow-[0_12px_32px_-20px_rgba(0,0,0,0.55)] backdrop-blur-md">
                Wuerzburg Blog Plattform
              </div>
              <div className="space-y-5 rounded-[2rem] border border-white/12 bg-[#120f0b]/46 p-6 text-white shadow-[0_30px_80px_-40px_rgba(0,0,0,0.75)] backdrop-blur-2xl md:p-8 lg:rounded-[2.5rem]">
                <div className="flex items-center gap-3">
                  <span className="h-2.5 w-2.5 rounded-full bg-[#ffb25b]" />
                  <span className="h-2.5 w-2.5 rounded-full bg-[#f1d2ac]/70" />
                  <p className="text-xs uppercase tracking-[0.35em] text-[#f0c996]">
                    Lebendige Themen im Wechsel
                  </p>
                </div>
                <div className="inline-flex rounded-full border border-white/12 bg-white/6 px-3 py-1 text-[11px] uppercase tracking-[0.28em] text-white/68">
                  Digitales Stadtmagazin
                </div>
                <div className="grid gap-4 md:grid-cols-[auto_1fr] md:items-start">
                  <div className="rounded-3xl border border-white/10 bg-black/18 px-4 py-3 text-left">
                    <p className="text-[11px] uppercase tracking-[0.35em] text-white/45">
                      Fokus
                    </p>
                    <p className="mt-2 text-3xl font-semibold text-[#f6e4cd] md:text-4xl">
                      01
                    </p>
                  </div>
                  <div className="space-y-3">
                    <p className="text-base font-medium text-white/72 md:text-xl">
                      Wurzburg zwischen
                    </p>
                    <div className="flex min-h-[132px] items-center justify-start md:min-h-[172px]">
                      <GooeyText
                        texts={["Geschichte", "Studienleben", "Weinkultur"]}
                        morphTime={1.35}
                        cooldownTime={1.15}
                        className="w-full"
                        textClassName="left-0 right-0 text-left text-5xl font-semibold tracking-tight text-[#fff3e5] md:text-7xl"
                      />
                    </div>
                    <p className="text-base font-medium text-white/72 md:text-xl">
                      am Main.
                    </p>
                  </div>
                </div>
                <p className="max-w-2xl text-base leading-8 text-white/72 md:text-lg">
                  Moderner, klarer, digitaler: Die Startseite fuehlt sich jetzt
                  eher wie ein zeitgenoessisches Journal an als wie ein
                  klassisches Stadtportal.
                </p>
                <div className="flex flex-col gap-3 pt-2 sm:flex-row">
                  <Link
                    href="/#galerie"
                    className={buttonVariants({
                      size: "lg",
                      className:
                        "rounded-full bg-[#1d140d] px-6 text-[#f7f0e4] hover:bg-[#402b1a]",
                    })}
                  >
                    Zur Galerie
                  </Link>
                  <Link
                    href="/themen"
                    className={buttonVariants({
                      size: "lg",
                      variant: "outline",
                      className:
                        "rounded-full border-[#8b5e34] bg-transparent px-6 text-[#8b5e34] hover:bg-[#8b5e34] hover:text-white",
                    })}
                  >
                    Zu den Themen
                  </Link>
                </div>
              </div>
            </div>

            <div className="grid gap-4 rounded-[2rem] border border-white/12 bg-[#fbf2e6]/16 p-5 shadow-[0_30px_80px_-40px_rgba(0,0,0,0.65)] backdrop-blur-2xl">
              <div className="flex items-center justify-between rounded-[1.75rem] bg-[#1d140d]/94 px-5 py-5 text-[#f7f0e4] shadow-[0_18px_50px_-30px_rgba(0,0,0,0.75)]">
                <div>
                  <p className="text-xs uppercase tracking-[0.3em] text-[#dcb98c]">
                    Redaktion
                  </p>
                  <p className="mt-1 text-lg font-semibold">
                    Einstiegspunkt fuer Verwaltung und spaetere Veroeffentlichung
                  </p>
                </div>
                <Shield className="h-9 w-9" />
              </div>

              <div className="grid gap-4 md:grid-cols-2">
                {highlights.map((item) => {
                  const Icon = item.icon;

                  return (
                    <article
                      key={item.title}
                      className="rounded-[1.6rem] border border-white/18 bg-[#fffaf4]/92 p-5 shadow-[0_18px_40px_-30px_rgba(0,0,0,0.35)]"
                    >
                      <Icon className="h-6 w-6 text-[#8b5e34]" />
                      <h2 className="mt-4 text-lg font-semibold">{item.title}</h2>
                      <p className="mt-2 text-sm leading-7 text-[#5b4533]">
                        {item.description}
                      </p>
                    </article>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      </section>

      <section id="themen" className="mx-auto max-w-7xl px-4 py-16 md:px-6">
        <div className="mb-8 flex items-end justify-between gap-6">
          <div>
            <p className="text-xs uppercase tracking-[0.35em] text-[#8b5e34]">
              Inhaltliche Felder
            </p>
            <h2 className="mt-3 text-3xl font-semibold md:text-4xl">
              Waehle einen Themenbereich und lies tiefer
            </h2>
          </div>
          <Link
            href="/themen"
            className={buttonVariants({
              variant: "outline",
              className:
                "hidden rounded-full border-[#8b5e34] bg-transparent px-5 text-[#8b5e34] hover:bg-[#8b5e34] hover:text-white md:inline-flex",
            })}
          >
            Alle Themen
          </Link>
        </div>

        <div className="grid gap-4 lg:grid-cols-4">
          {themes.map((theme) => (
            <Link
              key={theme.slug}
              href={`/themen/${theme.slug}`}
              className="group rounded-[1.75rem] border border-[#d8b88d]/70 bg-white px-5 py-6 shadow-[0_20px_60px_-45px_rgba(44,24,10,0.55)] transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_26px_70px_-38px_rgba(44,24,10,0.45)]"
            >
              <p className="text-xs uppercase tracking-[0.3em] text-[#8b5e34]">
                {theme.category}
              </p>
              <h3 className="mt-4 text-xl font-semibold leading-8">
                {theme.title}
              </h3>
              <p className="mt-3 text-sm leading-7 text-[#5b4533]">
                {theme.description}
              </p>
              <p className="mt-5 text-xs uppercase tracking-[0.28em] text-[#9c6b37]">
                {theme.articles.length} Unterthemen / Jetzt lesen
              </p>
            </Link>
          ))}
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 pb-16 md:px-6">
        <div className="rounded-[2rem] border border-[#d8b88d]/70 bg-white px-6 py-8 shadow-[0_20px_60px_-45px_rgba(44,24,10,0.55)]">
          <div className="flex flex-col gap-8 lg:flex-row lg:items-end lg:justify-between">
            <div className="max-w-2xl">
              <p className="text-xs uppercase tracking-[0.35em] text-[#8b5e34]">
                Neue Seite
              </p>
              <h2 className="mt-3 text-3xl font-semibold md:text-4xl">
                Eine zusaetzliche Blogseite fuer geteilte Themen ist angelegt
              </h2>
              <p className="mt-4 text-sm leading-7 text-[#5b4533]">
                Dort koennen wir naechstens Essen, Schule, Studium, Stadtleben
                und weitere Rubriken sauber als einzelne Beitragstypen
                weiterentwickeln.
              </p>
            </div>

            <Link
              href="/beitraege"
              className={buttonVariants({
                size: "lg",
                className:
                  "rounded-full bg-[#1d140d] px-6 text-[#f7f0e4] hover:bg-[#402b1a]",
              })}
            >
              Beitraege oeffnen
            </Link>
          </div>

          <div className="mt-8 grid gap-4 md:grid-cols-3">
            {categoryPreview.map((item) => (
              <article
                key={item.title}
                className="rounded-[1.5rem] border border-[#d8b88d]/70 bg-[#fff8ef] p-5"
              >
                <h3 className="text-lg font-semibold">{item.title}</h3>
                <p className="mt-2 text-sm leading-7 text-[#5b4533]">
                  {item.description}
                </p>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section id="galerie" className="scroll-mt-24 md:scroll-mt-32">
        <ExpandOnHover />
        <StickyScroll />
      </section>
    </main>
  );
}
