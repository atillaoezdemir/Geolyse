import Link from "next/link";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { notFound } from "next/navigation";

import { EditorialNavbar } from "@/components/ui/editorial-navbar";
import { buttonVariants } from "@/components/ui/button";
import { blogCategories, getBlogArticleBySlug } from "@/lib/beitragskategorien";

type BlogArticlePageProps = {
  params: Promise<{ slug: string; articleSlug: string }>;
};

export async function generateStaticParams() {
  return blogCategories.flatMap((category) =>
    category.articles.map((article) => ({
      slug: category.slug,
      articleSlug: article.slug,
    })),
  );
}

export default async function BlogArticlePage({
  params,
}: BlogArticlePageProps) {
  const { slug, articleSlug } = await params;
  const entry = getBlogArticleBySlug(slug, articleSlug);

  if (!entry) notFound();

  const { category, article } = entry;

  const navItems = [
    { label: "Start", href: "/" },
    { label: "Themen", href: "/themen" },
    { label: "Beitraege", href: "/beitraege" },
    { label: "Admin", href: "/admin" },
  ];

  return (
    <main className="min-h-screen bg-[#f7f0e4] pb-20 text-[#1d140d]">
      <EditorialNavbar
        brand="Journal Platform"
        items={navItems}
        ctaLabel="Redaktion"
        ctaHref="/admin"
        activeHref="/beitraege"
      />

      <section className="mx-auto max-w-7xl px-4 pb-8 pt-10 md:px-6 md:pt-14">
        <div className="grid gap-6 lg:grid-cols-[1.15fr_0.85fr]">
          <div className="rounded-[2.25rem] border border-[#ead7be] bg-[linear-gradient(135deg,#fffaf4_0%,#f6ebdb_48%,#ecd4b2_100%)] p-8 shadow-[0_28px_80px_-44px_rgba(44,24,10,0.35)]">
            <Link
              href={`/beitraege/${category.slug}`}
              className="inline-flex items-center gap-2 text-sm font-medium text-[#8f6948] transition hover:text-[#241912]"
            >
              <ArrowLeft className="h-4 w-4" />
              Zurueck zu {category.title}
            </Link>

            <p className="mt-6 text-xs uppercase tracking-[0.35em] text-[#9c6b37]">
              {article.kicker}
            </p>
            <h1 className="mt-4 max-w-4xl font-serif text-4xl leading-tight md:text-6xl">
              {article.title}
            </h1>
            <p className="mt-6 max-w-3xl text-base leading-8 text-[#5b4533] md:text-lg">
              {article.excerpt}
            </p>
          </div>

          <aside className="rounded-[2.25rem] border border-[#e2c8a5]/70 bg-white/90 p-8 shadow-[0_22px_60px_-42px_rgba(44,24,10,0.35)]">
            <p className="text-xs uppercase tracking-[0.32em] text-[#9c6b37]">
              Artikelinfo
            </p>
            <div className="mt-5 space-y-3 text-sm leading-7 text-[#5b4533]">
              <p>
                Kategorie: <span className="text-[#241912]">{category.title}</span>
              </p>
              <p>
                Format: <span className="text-[#241912]">{article.kicker}</span>
              </p>
              <p>
                Umfang:{" "}
                <span className="text-[#241912]">
                  {article.paragraphs.length + 2} Textbloecke
                </span>
              </p>
            </div>
            <Link
              href="/beitraege"
              className={buttonVariants({
                className:
                  "mt-8 rounded-full bg-[#1d140d] px-5 text-[#f8efe2] hover:bg-[#402b1a]",
              })}
            >
              Alle Blogbereiche
              <ArrowRight className="ml-2 h-4 w-4" />
            </Link>
          </aside>
        </div>
      </section>

      <section className="mx-auto max-w-4xl px-4 md:px-6">
        <article className="rounded-[2.25rem] border border-[#e2c8a5]/70 bg-white/92 p-8 shadow-[0_22px_60px_-42px_rgba(44,24,10,0.35)] md:p-12">
          <div className="max-w-none space-y-8 text-lg leading-9 text-[#3f2f22]">
            <p className="font-serif text-2xl leading-10 text-[#241912]">
              {article.body}
            </p>

            {article.paragraphs.map((paragraph) => (
              <p key={paragraph}>{paragraph}</p>
            ))}

            <div className="rounded-[1.75rem] border border-[#ead7be] bg-[#fff8ef] p-6">
              <p className="text-xs uppercase tracking-[0.32em] text-[#9c6b37]">
                Redaktionelle Notiz
              </p>
              <p className="mt-4 text-base leading-8 text-[#5b4533]">
                Dieser Text ist aktuell bewusst als visuelle Langform angelegt,
                damit Typografie, Weissraum, Kartenfluss und Leselaenge im
                Frontend sauber wirken. Echte Inhalte koennen spaeter direkt in
                dieselbe Struktur eingesetzt werden.
              </p>
            </div>
          </div>
        </article>
      </section>
    </main>
  );
}
