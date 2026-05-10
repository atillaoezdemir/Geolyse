import Link from "next/link";
import {
  ArrowLeft,
  ArrowRight,
  BookOpenText,
  Building2,
  Coffee,
  GraduationCap,
  MapPinned,
  UtensilsCrossed,
} from "lucide-react";

import { buttonVariants } from "@/components/ui/button";
import { Gallery4 } from "@/components/ui/gallery4";
import { blogCategories } from "@/lib/beitragskategorien";

const categories = [
  {
    slug: "essen",
    title: "Essen",
    description:
      "Spaeter sammeln wir hier Empfehlungen, Cafes, Restaurants und kulinarische Orte in Wuerzburg.",
    icon: UtensilsCrossed,
  },
  {
    slug: "schule-und-studium",
    title: "Schule und Studium",
    description:
      "Hier entstehen Inhalte zu JMU, THWS, Unterricht, Lernen und studentischem Alltag.",
    icon: GraduationCap,
  },
  {
    slug: "stadtleben",
    title: "Stadtleben",
    description:
      "Dieser Bereich ist fuer Mainufer, Altstadt, Veranstaltungen und taegliche Wege durch die Stadt gedacht.",
    icon: MapPinned,
  },
  {
    slug: "orte-und-perspektiven",
    title: "Orte und Perspektiven",
    description:
      "Hier koennen spaeter besondere Plaetze, Aussichtspunkte und historische Perspektiven erscheinen.",
    icon: Building2,
  },
];

const draftPosts = [
  {
    label: "Entwurf",
    title: "Zwischen Vorlesung und Altstadt: ein typischer Tag in Wuerzburg",
    description:
      "Ein kuenftiger Beitrag ueber Studium, Wege durch die Innenstadt und den Rhythmus zwischen Campus und Main.",
  },
  {
    label: "Entwurf",
    title: "Wo man sich in Wuerzburg trifft: Cafes, Bruecke und belebte Ecken",
    description:
      "Eine spaetere Sammlung sozialer Orte, an denen Stadtleben und studentische Kultur sichtbar werden.",
  },
  {
    label: "Entwurf",
    title: "Essen in Wuerzburg: vom schnellen Mittag bis zum langen Abend",
    description:
      "Ein Platzhalter fuer kulinarische Formate, die wir spaeter mit echten Inhalten und Bildern fuellen.",
  },
];

export default function BeitraegePage() {
  const featuredCategoryItems = blogCategories.map((category, index) => ({
    id: category.slug,
    title: category.title,
    description: category.description,
    href: `/beitraege/${category.slug}`,
    image: [
      "/gallery-wuerzburg/weinberg.jpg",
      "/gallery-wuerzburg/neue-universitaet.jpg",
      "/gallery-wuerzburg/main-panorama.jpg",
      "/gallery-wuerzburg/festung-main.jpg",
    ][index % 4],
  }));

  featuredCategoryItems.push({
    id: "beitraege-overview",
    title: "Blogbereich",
    description:
      "Ein direkter Einstieg in alle Blogkategorien mit klaren Teasern und vollstaendigen Lesestrecken.",
    href: "/beitraege",
    image: "/gallery-wuerzburg/alte-mainbruecke.jpg",
  });

  return (
    <main className="min-h-screen bg-[#f7f0e4] text-[#1d140d]">
      <section className="border-b border-[#cbb08c]/60 bg-[linear-gradient(145deg,#f7f0e4_0%,#efe0ca_55%,#d8c0a0_100%)] px-4 py-12 md:px-6">
        <div className="mx-auto max-w-7xl">
          <Link
            href="/"
            className={buttonVariants({
              variant: "ghost",
              className:
                "mb-8 rounded-full px-0 text-[#8b5e34] hover:bg-transparent hover:text-[#1d140d]",
            })}
          >
            <ArrowLeft className="mr-2 h-4 w-4" />
            Zurueck zur Startseite
          </Link>

          <div className="grid gap-8 lg:grid-cols-[1.15fr_0.85fr]">
            <div>
              <p className="text-xs uppercase tracking-[0.35em] text-[#8b5e34]">
                Beitraege und Themen
              </p>
              <h1 className="mt-4 max-w-4xl text-5xl font-semibold tracking-tight md:text-6xl">
                Der zweite Bereich fuer geteilte Inhalte und kuenftige Blogposts
              </h1>
              <p className="mt-5 max-w-2xl text-lg leading-8 text-[#4f3826]">
                Diese Seite ist der Grundstein fuer Inhalte zu Essen, Schule,
                Studium und Stadtleben. Von hier aus koennen wir spaeter echte
                Artikel, Kategorien und Filter ausbauen.
              </p>
            </div>

            <div className="rounded-[2rem] border border-[#b99870]/50 bg-[#fff8ef]/80 p-6 shadow-[0_30px_80px_-40px_rgba(44,24,10,0.45)]">
              <p className="text-xs uppercase tracking-[0.35em] text-[#8b5e34]">
                Redaktioneller Hinweis
              </p>
              <p className="mt-4 text-sm leading-7 text-[#5b4533]">
                Bilder und finale Inhalte koennen wir spaeter ergaenzen. Im
                Moment steht hier die Struktur, damit wir die Bloglogik sauber
                weiterbauen.
              </p>
              <Link
                href="/admin"
                className={buttonVariants({
                  className:
                    "mt-6 rounded-full bg-[#1d140d] px-6 text-[#f7f0e4] hover:bg-[#402b1a]",
                })}
              >
                Zum Admin Bereich
              </Link>
            </div>
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-16 md:px-6">
        <Gallery4
          title="Ausgewaehlte Kategorien"
          description="Der Blogbereich wird hier als grossflaechige Story-Auswahl gezeigt. Jede Karte fuehrt direkt in eine vollstaendige Kategorieansicht."
          items={featuredCategoryItems}
        />

        <div className="mb-8 flex items-end justify-between gap-6">
          <div>
            <p className="text-xs uppercase tracking-[0.35em] text-[#8b5e34]">
              Kategorien
            </p>
            <h2 className="mt-3 text-3xl font-semibold md:text-4xl">
              Daraus entsteht der Blogbereich
            </h2>
          </div>
          <BookOpenText className="hidden h-8 w-8 text-[#8b5e34] md:block" />
        </div>

        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
          {categories.map((category) => {
            const Icon = category.icon;
            const linkedCategory = blogCategories.find(
              (entry) => entry.slug === category.slug,
            );

            return (
              <Link
                key={category.title}
                href={`/beitraege/${category.slug}`}
                className="group rounded-[1.75rem] border border-[#d8b88d]/70 bg-white p-6 shadow-[0_20px_60px_-45px_rgba(44,24,10,0.55)] transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_26px_70px_-38px_rgba(44,24,10,0.45)]"
              >
                <Icon className="h-6 w-6 text-[#8b5e34]" />
                <h3 className="mt-4 text-xl font-semibold">{category.title}</h3>
                <p className="mt-3 text-sm leading-7 text-[#5b4533]">
                  {category.description}
                </p>
                {linkedCategory ? (
                  <p className="mt-5 inline-flex items-center text-xs uppercase tracking-[0.28em] text-[#9c6b37]">
                    {linkedCategory.articles.length} Unterthemen
                    <ArrowRight className="ml-2 h-3.5 w-3.5" />
                  </p>
                ) : null}
              </Link>
            );
          })}
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 pb-16 md:px-6">
        <div className="rounded-[2rem] border border-[#d8b88d]/70 bg-white px-6 py-8 shadow-[0_20px_60px_-45px_rgba(44,24,10,0.55)]">
          <div className="mb-8 flex items-end justify-between gap-6">
            <div>
              <p className="text-xs uppercase tracking-[0.35em] text-[#8b5e34]">
                Erste Entwuerfe
              </p>
              <h2 className="mt-3 text-3xl font-semibold md:text-4xl">
                Platz fuer kommende Blogveroeffentlichungen
              </h2>
            </div>
            <Coffee className="hidden h-8 w-8 text-[#8b5e34] md:block" />
          </div>

          <div className="grid gap-4 lg:grid-cols-3">
            {draftPosts.map((post) => (
              <article
                key={post.title}
                className="rounded-[1.5rem] border border-[#d8b88d]/70 bg-[#fff8ef] p-5"
              >
                <p className="text-xs uppercase tracking-[0.3em] text-[#8b5e34]">
                  {post.label}
                </p>
                <h3 className="mt-4 text-xl font-semibold leading-8">
                  {post.title}
                </h3>
                <p className="mt-3 text-sm leading-7 text-[#5b4533]">
                  {post.description}
                </p>
              </article>
            ))}
          </div>
        </div>
      </section>
    </main>
  );
}
