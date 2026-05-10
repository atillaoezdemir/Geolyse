import Link from "next/link";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { notFound } from "next/navigation";

import { EditorialNavbar } from "@/components/ui/editorial-navbar";
import { buttonVariants } from "@/components/ui/button";
import { getThemeBySlug, themes } from "@/lib/themen";

type ThemeDetailPageProps = {
  params: Promise<{ slug: string }>;
};

export async function generateStaticParams() {
  return themes.map((theme) => ({ slug: theme.slug }));
}

export default async function ThemeDetailPage({ params }: ThemeDetailPageProps) {
  const { slug } = await params;
  const theme = getThemeBySlug(slug);

  if (!theme) notFound();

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
        activeHref="/themen"
      />

      <section className="mx-auto max-w-7xl px-4 pb-8 pt-10 md:px-6 md:pt-14">
        <div className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
          <div className="rounded-[2.25rem] border border-[#ead7be] bg-[linear-gradient(135deg,#fffaf4_0%,#f6ebdb_50%,#ecd4b2_100%)] p-8 shadow-[0_28px_80px_-44px_rgba(44,24,10,0.35)]">
            <Link
              href="/themen"
              className="inline-flex items-center gap-2 text-sm font-medium text-[#8f6948] transition hover:text-[#241912]"
            >
              <ArrowLeft className="h-4 w-4" />
              Zur Themenauswahl
            </Link>
            <p className="mt-6 text-xs uppercase tracking-[0.35em] text-[#9c6b37]">
              {theme.category}
            </p>
            <h1 className="mt-4 font-serif text-4xl leading-tight md:text-6xl">
              {theme.title}
            </h1>
            <p className="mt-5 max-w-3xl text-base leading-8 text-[#5b4533] md:text-lg">
              {theme.description}
            </p>
          </div>

          <aside className="rounded-[2.25rem] border border-[#e2c8a5]/70 bg-white/90 p-8 shadow-[0_22px_60px_-42px_rgba(44,24,10,0.35)]">
            <p className="text-xs uppercase tracking-[0.32em] text-[#9c6b37]">
              Fokus
            </p>
            <p className="mt-4 text-sm leading-7 text-[#5b4533]">
              {theme.overview}
            </p>
            <div className="mt-6 space-y-3 text-sm text-[#6b5543]">
              <p>{theme.accent}</p>
              <p>{theme.readingTime}</p>
              <p>{theme.articles.length} Unterthemen</p>
            </div>
            <Link
              href="/beitraege"
              className={buttonVariants({
                className:
                  "mt-8 rounded-full bg-[#1d140d] px-5 text-[#f8efe2] hover:bg-[#402b1a]",
              })}
            >
              Weiter zu Beitraegen
              <ArrowRight className="ml-2 h-4 w-4" />
            </Link>
          </aside>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-8 md:px-6">
        <div className="grid gap-5 lg:grid-cols-3">
          {theme.articles.map((article, index) => (
            <article
              key={article.title}
              className="rounded-[2rem] border border-[#e2c8a5]/70 bg-white/92 p-7 shadow-[0_22px_60px_-42px_rgba(44,24,10,0.35)]"
            >
              <p className="text-xs uppercase tracking-[0.32em] text-[#9c6b37]">
                {article.kicker}
              </p>
              <div className="mt-5 flex items-start justify-between gap-3">
                <h2 className="font-serif text-2xl leading-tight text-[#241912]">
                  {article.title}
                </h2>
                <span className="rounded-full bg-[#f4e6d3] px-3 py-1 text-xs font-medium text-[#8f6948]">
                  0{index + 1}
                </span>
              </div>
              <p className="mt-4 text-sm leading-7 text-[#5b4533] md:text-base">
                {article.excerpt}
              </p>
              <div className="mt-6 h-px bg-[#ead7be]" />
              <p className="mt-6 text-sm leading-8 text-[#4d382a] md:text-base">
                {article.body}
              </p>
            </article>
          ))}
        </div>
      </section>
    </main>
  );
}
