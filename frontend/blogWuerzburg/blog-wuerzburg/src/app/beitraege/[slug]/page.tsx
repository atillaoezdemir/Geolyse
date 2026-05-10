import Link from "next/link";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { notFound } from "next/navigation";

import { EditorialNavbar } from "@/components/ui/editorial-navbar";
import { buttonVariants } from "@/components/ui/button";
import { blogCategories, getBlogCategoryBySlug } from "@/lib/beitragskategorien";

type BlogCategoryPageProps = {
  params: Promise<{ slug: string }>;
};

export async function generateStaticParams() {
  return blogCategories.map((category) => ({ slug: category.slug }));
}

export default async function BlogCategoryPage({ params }: BlogCategoryPageProps) {
  const { slug } = await params;
  const category = getBlogCategoryBySlug(slug);

  if (!category) notFound();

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
        <div className="grid gap-6 lg:grid-cols-[1.1fr_0.9fr]">
          <div className="rounded-[2.25rem] border border-[#ead7be] bg-[linear-gradient(135deg,#fffaf4_0%,#f6ebdb_50%,#ecd4b2_100%)] p-8 shadow-[0_28px_80px_-44px_rgba(44,24,10,0.35)]">
            <Link
              href="/beitraege"
              className="inline-flex items-center gap-2 text-sm font-medium text-[#8f6948] transition hover:text-[#241912]"
            >
              <ArrowLeft className="h-4 w-4" />
              Zurueck zu Beitraegen
            </Link>
            <p className="mt-6 text-xs uppercase tracking-[0.35em] text-[#9c6b37]">
              Kategorie
            </p>
            <h1 className="mt-4 font-serif text-4xl leading-tight md:text-6xl">
              {category.title}
            </h1>
            <p className="mt-5 max-w-3xl text-base leading-8 text-[#5b4533] md:text-lg">
              {category.description}
            </p>
          </div>

          <aside className="rounded-[2.25rem] border border-[#e2c8a5]/70 bg-white/90 p-8 shadow-[0_22px_60px_-42px_rgba(44,24,10,0.35)]">
            <p className="text-xs uppercase tracking-[0.32em] text-[#9c6b37]">
              Ueberblick
            </p>
            <p className="mt-4 text-sm leading-7 text-[#5b4533]">
              {category.overview}
            </p>
            <div className="mt-6 space-y-3 text-sm text-[#6b5543]">
              <p>{category.accent}</p>
              <p>{category.readingTime}</p>
              <p>{category.articles.length} Unterthemen</p>
            </div>
            <Link
              href="/themen"
              className={buttonVariants({
                className:
                  "mt-8 rounded-full bg-[#1d140d] px-5 text-[#f8efe2] hover:bg-[#402b1a]",
              })}
            >
              Zu den Themen
              <ArrowRight className="ml-2 h-4 w-4" />
            </Link>
          </aside>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-8 md:px-6">
        <div className="grid gap-5 lg:grid-cols-3">
          {category.articles.map((article, index) => (
            <Link
              key={article.title}
              href={`/beitraege/${category.slug}/${article.slug}`}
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
              <div className="mt-6 space-y-4 text-sm leading-7 text-[#5b4533]">
                {article.paragraphs.slice(0, 2).map((paragraph) => (
                  <p key={paragraph}>{paragraph}</p>
                ))}
              </div>
              <div className="mt-8 inline-flex items-center text-sm font-medium text-[#8f6948] transition hover:text-[#241912]">
                Artikel oeffnen
                <ArrowRight className="ml-2 h-4 w-4" />
              </div>
            </Link>
          ))}
        </div>
      </section>
    </main>
  );
}
