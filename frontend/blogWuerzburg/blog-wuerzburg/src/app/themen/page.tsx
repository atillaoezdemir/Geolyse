import { EditorialNavbar } from "@/components/ui/editorial-navbar";
import { Gallery4 } from "@/components/ui/gallery4";
import { themes } from "@/lib/themen";

const navItems = [
  { label: "Start", href: "/" },
  { label: "Themen", href: "/themen" },
  { label: "Galerie", href: "/#galerie" },
  { label: "Beitraege", href: "/beitraege" },
];

export default function ThemenPage() {
  const featuredThemeItems = [
    ...themes.map((theme, index) => ({
      id: theme.slug,
      title: theme.category,
      description: theme.description,
      href: `/themen/${theme.slug}`,
      image: [
        "/gallery-wuerzburg/residenz.jpg",
        "/gallery-wuerzburg/alte-mainbruecke.jpg",
        "/gallery-wuerzburg/neue-universitaet.jpg",
        "/gallery-wuerzburg/main-panorama.jpg",
      ][index % 4],
    })),
    {
      id: "themen-overview",
      title: "Themenwelt",
      description:
        "Ein schneller Einstieg in alle Themenbereiche des Wuerzburg Journals mit editorischer Auswahl.",
      href: "/themen",
      image: "/uploads/Wuerburg_Mainfestung_TourismusWuerzburg.jpg",
    },
  ];

  return (
    <main className="min-h-screen bg-[#f7f0e4] pb-16 text-[#1d140d]">
      <EditorialNavbar
        brand="Journal Platform"
        items={navItems}
        ctaLabel="Redaktion"
        ctaHref="/admin"
        activeHref="/themen"
      />

      <section className="mx-auto max-w-7xl px-4 pb-6 pt-10 md:px-6 md:pt-14">
        <div className="rounded-[2.25rem] border border-[#ead7be] bg-[linear-gradient(135deg,#fffaf4_0%,#f7ecdd_55%,#ecd3b0_100%)] p-8 shadow-[0_28px_80px_-44px_rgba(44,24,10,0.35)]">
          <p className="text-xs uppercase tracking-[0.35em] text-[#9c6b37]">
            Themenwelt
          </p>
          <h1 className="mt-4 max-w-4xl font-serif text-4xl leading-tight md:text-6xl">
            Waehle ein Thema und tauche tiefer in das moderne Wuerzburg Journal ein.
          </h1>
          <p className="mt-5 max-w-2xl text-base leading-8 text-[#5b4533] md:text-lg">
            Jede Rubrik fuehrt in eine eigene Seite mit kuratierten Unterthemen,
            klaren Texten und einer ruhigeren Lesestruktur fuer laengere Inhalte.
          </p>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-8 md:px-6">
        <Gallery4
          title="Ausgewaehlte Themen"
          description="Drei grosszuegige Einstiegskarten zeigen die wichtigsten Themenfelder des Journals. Ein Klick fuehrt direkt in die vollstaendige Lesestrecke."
          items={featuredThemeItems}
        />
      </section>
    </main>
  );
}
