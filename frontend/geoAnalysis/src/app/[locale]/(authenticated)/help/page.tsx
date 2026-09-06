"use client";

import { useMemo, useState } from "react";
import {
  AlertTriangle,
  ArrowRight,
  BookOpen,
  CheckCircle2,
  ChevronRight,
  Compass,
  ExternalLink,
  FileSearch,
  FolderKanban,
  HelpCircle,
  Info,
  Scale,
  Search,
  Settings,
  TrendingUp,
  Workflow,
  Wrench,
  X,
} from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useTranslations } from "next-intl";

import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from "@/components/ui/accordion";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import {
  type GuideCategory,
  type GuideSection,
  getHelpData,
} from "@/lib/help-content";
import { cn } from "@/lib/utils";

const ICON_MAP = {
  Compass,
  FolderKanban,
  Workflow,
  FileSearch,
  TrendingUp,
  Wrench,
  Scale,
  Settings,
};

export default function HelpPage() {
  const { locale } = useParams<{ locale: string }>();
  const t = useTranslations("help");
  const isDe = locale === "de";
  const helpData = useMemo(() => getHelpData(locale || "de"), [locale]);

  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState<GuideCategory | "all">("all");

  const normalizedQuery = searchQuery.trim().toLowerCase();

  // Filter guide sections based on search query and category
  const filteredGuideSections = useMemo(() => {
    return helpData.guideSections.filter((section) => {
      const matchesCategory =
        selectedCategory === "all" || section.category === selectedCategory;

      if (!matchesCategory) return false;
      if (!normalizedQuery) return true;

      const titleMatch = section.title.toLowerCase().includes(normalizedQuery);
      const summaryMatch = section.summary.toLowerCase().includes(normalizedQuery);
      const calloutMatch = section.callout?.text.toLowerCase().includes(normalizedQuery);
      const stepsMatch = section.steps?.some(
        (step) =>
          step.title.toLowerCase().includes(normalizedQuery) ||
          step.description.toLowerCase().includes(normalizedQuery),
      );

      return titleMatch || summaryMatch || calloutMatch || stepsMatch;
    });
  }, [helpData.guideSections, normalizedQuery, selectedCategory]);

  // Filter FAQs based on search query and category
  const filteredFaqs = useMemo(() => {
    return helpData.faqs.filter((faq) => {
      const matchesCategory =
        selectedCategory === "all" || faq.category === selectedCategory;

      if (!matchesCategory) return false;
      if (!normalizedQuery) return true;

      const questionMatch = faq.question.toLowerCase().includes(normalizedQuery);
      const answerMatch = faq.answer.toLowerCase().includes(normalizedQuery);

      return questionMatch || answerMatch;
    });
  }, [helpData.faqs, normalizedQuery, selectedCategory]);

  // Auto-expand all matching FAQs when searching
  const openFaqValues = useMemo(() => {
    if (normalizedQuery) {
      return filteredFaqs.map((faq) => faq.id);
    }
    return [];
  }, [normalizedQuery, filteredFaqs]);

  const totalResults = filteredGuideSections.length + filteredFaqs.length;
  const hasActiveSearch = normalizedQuery.length > 0;

  return (
    <div className="w-full space-y-8 pb-16">
      {/* Hero Header */}
      <header className="relative isolate overflow-hidden rounded-3xl bg-[#f45d12] px-6 py-8 text-white shadow-[0_20px_50px_rgba(244,93,18,0.22)] dark:bg-[#7d2c0b] md:px-10 md:py-10">
        <div className="absolute inset-0 -z-10 bg-[radial-gradient(circle_at_8%_4%,rgba(255,255,255,0.26),transparent_30%),linear-gradient(145deg,#f7671f_0%,#f45d12_58%,#c9440d_100%)] dark:bg-[radial-gradient(circle_at_12%_4%,rgba(255,177,117,0.22),transparent_28%),linear-gradient(145deg,#8b2f0b_0%,#642108_62%,#2b1711_100%)]" />
        <div className="absolute -right-16 -top-28 -z-10 size-[25rem] rounded-full border-[28px] border-black/10" />
        <div className="absolute -bottom-36 right-1/4 -z-10 size-56 rounded-full border-[18px] border-white/10" />

        <div className="relative max-w-3xl">
          <div className="inline-flex items-center gap-2 rounded-full border border-white/25 bg-white/10 px-3 py-1 text-xs font-semibold uppercase tracking-wider text-white backdrop-blur-sm">
            <BookOpen size={14} />
            <span>GEOlyse Documentation</span>
          </div>
          <h1 className="mt-4 text-3xl font-bold tracking-tight text-white sm:text-4xl md:text-5xl">
            {t("page_title")}
          </h1>
          <p className="mt-3 text-sm leading-relaxed text-white/90 sm:text-base md:text-lg">
            {t("page_subtitle")}
          </p>

          {/* Search bar */}
          <div className="relative mt-6 max-w-xl">
            <label htmlFor="help-search-input" className="sr-only">
              {t("search_placeholder")}
            </label>
            <div className="relative flex items-center">
              <Search
                className="pointer-events-none absolute left-4 size-5 text-muted-foreground"
                aria-hidden="true"
              />
              <input
                id="help-search-input"
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={t("search_placeholder")}
                className="h-12 w-full rounded-2xl border border-white/20 bg-background/95 pl-12 pr-10 text-sm font-medium text-foreground shadow-lg backdrop-blur-sm transition placeholder:text-muted-foreground focus:border-primary focus:bg-background focus:outline-none focus:ring-2 focus:ring-primary/20 dark:bg-background/90"
              />
              {searchQuery && (
                <button
                  type="button"
                  onClick={() => setSearchQuery("")}
                  aria-label={t("search_clear")}
                  className="absolute right-3 flex size-7 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-muted hover:text-foreground cursor-pointer"
                >
                  <X size={16} />
                </button>
              )}
            </div>
            {hasActiveSearch && (
              <p className="mt-2 text-xs font-semibold text-white/90">
                {t("search_results_count", { count: totalResults })}
              </p>
            )}
          </div>
        </div>
      </header>

      {/* Category Filter Chips */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        <button
          type="button"
          onClick={() => setSelectedCategory("all")}
          className={cn(
            "rounded-xl px-3.5 py-1.5 text-xs font-semibold whitespace-nowrap transition-all cursor-pointer",
            selectedCategory === "all"
              ? "bg-primary text-primary-foreground shadow-xs"
              : "border border-border bg-card text-muted-foreground hover:border-primary/40 hover:text-foreground",
          )}
        >
          {t("category_filter_all")}
        </button>
        {(Object.keys(helpData.categories) as GuideCategory[]).map((catKey) => {
          const isSelected = selectedCategory === catKey;
          return (
            <button
              key={catKey}
              type="button"
              onClick={() => setSelectedCategory(catKey)}
              className={cn(
                "rounded-xl px-3.5 py-1.5 text-xs font-semibold whitespace-nowrap transition-all cursor-pointer",
                isSelected
                  ? "bg-primary text-primary-foreground shadow-xs"
                  : "border border-border bg-card text-muted-foreground hover:border-primary/40 hover:text-foreground",
              )}
            >
              {helpData.categories[catKey]}
            </button>
          );
        })}
      </div>

      {/* Main Content Layout (Table of Contents + Guide & FAQ) */}
      <div className="grid gap-8 lg:grid-cols-[260px_minmax(0,1fr)] xl:grid-cols-[280px_minmax(0,1fr)]">
        {/* Sticky Table of Contents (Desktop) */}
        <aside className="hidden lg:block">
          <div className="sticky top-6 rounded-2xl border border-border bg-card p-5 shadow-xs space-y-4">
            <h2 className="text-xs font-bold uppercase tracking-[0.14em] text-muted-foreground">
              {t("table_of_contents")}
            </h2>
            <nav aria-label={t("table_of_contents")} className="space-y-1">
              <p className="px-2 pt-1 text-[11px] font-semibold text-primary uppercase tracking-wider">
                {t("user_guide_title")}
              </p>
              {filteredGuideSections.map((sec) => (
                <a
                  key={sec.id}
                  href={`#${sec.id}`}
                  className="flex items-center gap-2 rounded-lg px-2.5 py-1.5 text-xs font-medium text-muted-foreground transition hover:bg-muted hover:text-foreground"
                >
                  <ChevronRight size={12} className="shrink-0 text-muted-foreground/60" />
                  <span className="truncate">{sec.title}</span>
                </a>
              ))}

              <div className="my-2 border-t border-border/70" />

              <a
                href="#faq"
                className="flex items-center gap-2 rounded-lg px-2.5 py-2 text-xs font-bold text-foreground transition hover:bg-primary/10 hover:text-primary"
              >
                <HelpCircle size={14} className="shrink-0 text-primary" />
                <span>{t("faq_title")}</span>
              </a>
            </nav>

            <div className="border-t border-border/70 pt-3">
              <p className="text-[11px] text-muted-foreground/80 leading-relaxed">
                {isDe
                  ? "Klicken Sie auf einen Abschnitt, um direkt dorthin zu scrollen."
                  : "Click any section to jump directly to its content."}
              </p>
            </div>
          </div>
        </aside>

        {/* Right Content Stream */}
        <main className="space-y-12 min-w-0">
          {/* Empty search state */}
          {hasActiveSearch && totalResults === 0 && (
            <div className="rounded-3xl border border-dashed border-border bg-card p-12 text-center shadow-xs">
              <HelpCircle className="mx-auto size-12 text-muted-foreground/50" />
              <h3 className="mt-4 text-base font-semibold text-foreground">
                {t("search_no_results_title")}
              </h3>
              <p className="mt-1 text-sm text-muted-foreground max-w-md mx-auto">
                {t("search_no_results_desc")}
              </p>
              <button
                type="button"
                onClick={() => {
                  setSearchQuery("");
                  setSelectedCategory("all");
                }}
                className="mt-5 inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground shadow-sm transition hover:bg-primary/90 cursor-pointer"
              >
                {t("search_clear")}
              </button>
            </div>
          )}

          {/* 1. User Guide Section */}
          {filteredGuideSections.length > 0 && (
            <section aria-labelledby="user-guide-heading" className="space-y-8">
              <div className="flex items-center justify-between border-b border-border/80 pb-4">
                <div>
                  <h2
                    id="user-guide-heading"
                    className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl"
                  >
                    {t("user_guide_title")}
                  </h2>
                  <p className="mt-1 text-sm text-muted-foreground">
                    {isDe
                      ? "Schritt-für-Schritt-Anleitungen zu den wichtigsten Workflows in GeoLyse."
                      : "Step-by-step documentation covering key workflows in GeoLyse."}
                  </p>
                </div>
                <Badge variant="secondary" className="px-3 py-1 font-semibold text-xs">
                  {filteredGuideSections.length} {isDe ? "Kapitel" : "Chapters"}
                </Badge>
              </div>

              <div className="space-y-8">
                {filteredGuideSections.map((section) => (
                  <GuideCard
                    key={section.id}
                    section={section}
                    locale={locale}
                    stepLabel={t("step_label")}
                    directAccessLabel={t("related_link_prefix")}
                  />
                ))}
              </div>
            </section>
          )}

          {/* 2. FAQ Section */}
          <section id="faq" aria-labelledby="faq-heading" className="scroll-mt-8 space-y-6 pt-4">
            <div className="flex items-center justify-between border-b border-border/80 pb-4">
              <div>
                <h2
                  id="faq-heading"
                  className="text-2xl font-bold tracking-tight text-foreground sm:text-3xl"
                >
                  {t("faq_title")}
                </h2>
                <p className="mt-1 text-sm text-muted-foreground">
                  {isDe
                    ? "Antworten auf häufige Fragen rund um Crawling, Pipelines, Scoring und Kontoverwaltung."
                    : "Answers to common questions regarding crawling, pipelines, scoring, and account setup."}
                </p>
              </div>
              <Badge variant="secondary" className="px-3 py-1 font-semibold text-xs">
                {filteredFaqs.length} {isDe ? "Fragen" : "Questions"}
              </Badge>
            </div>

            {filteredFaqs.length === 0 ? (
              <p className="text-sm text-muted-foreground py-4">
                {isDe
                  ? "Keine Fragen für den ausgewählten Filter vorhanden."
                  : "No questions match the selected filter."}
              </p>
            ) : (
              <div className="rounded-3xl border border-border bg-card p-4 sm:p-6 shadow-xs">
                <Accordion
                  type="multiple"
                  value={openFaqValues.length > 0 ? openFaqValues : undefined}
                >
                  {filteredFaqs.map((faq) => (
                    <AccordionItem key={faq.id} value={faq.id}>
                      <AccordionTrigger
                        value={faq.id}
                        badge={
                          <span className="inline-flex items-center justify-center rounded-md bg-primary/10 px-2 py-0.5 text-[11px] font-bold text-primary shrink-0">
                            FAQ
                          </span>
                        }
                      >
                        {faq.question}
                      </AccordionTrigger>
                      <AccordionContent value={faq.id} className="pt-1">
                        <p className="text-foreground/90">{faq.answer}</p>
                        {faq.relatedGuideSectionId && (
                          <div className="mt-3">
                            <a
                              href={`#${faq.relatedGuideSectionId}`}
                              className="inline-flex items-center gap-1.5 text-xs font-semibold text-primary hover:underline"
                            >
                              <span>{t("open_guide_section")}</span>
                              <ArrowRight size={13} />
                            </a>
                          </div>
                        )}
                      </AccordionContent>
                    </AccordionItem>
                  ))}
                </Accordion>
              </div>
            )}
          </section>
        </main>
      </div>
    </div>
  );
}

function GuideCard({
  section,
  locale,
  stepLabel,
  directAccessLabel,
}: {
  section: GuideSection;
  locale: string;
  stepLabel: string;
  directAccessLabel: string;
}) {
  const IconComponent = ICON_MAP[section.iconName] || BookOpen;

  return (
    <article
      id={section.id}
      className="scroll-mt-8 rounded-3xl border border-border bg-card p-6 shadow-sm transition-all sm:p-8 space-y-6"
    >
      {/* Chapter header */}
      <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
        <div className="flex items-start gap-4">
          <span className="flex size-12 shrink-0 items-center justify-center rounded-2xl bg-primary/15 text-primary shadow-xs">
            <IconComponent size={24} />
          </span>
          <div>
            <h3 className="text-xl font-bold tracking-tight text-foreground sm:text-2xl">
              {section.title}
            </h3>
            <p className="mt-1.5 text-sm leading-relaxed text-muted-foreground">
              {section.summary}
            </p>
          </div>
        </div>

        {section.deepLink && (
          <Link
            href={`/${locale}${section.deepLink.href}`}
            title={`${directAccessLabel} ${section.deepLink.label}`}
            className="inline-flex shrink-0 items-center gap-1.5 rounded-xl border border-border bg-background px-3.5 py-2 text-xs font-semibold text-foreground shadow-xs transition hover:border-primary/50 hover:bg-muted hover:text-primary cursor-pointer self-start"
          >
            <span>{section.deepLink.label}</span>
            <ExternalLink size={14} className="text-muted-foreground" />
          </Link>
        )}
      </div>

      {/* Step-by-step instructions */}
      {section.steps && section.steps.length > 0 && (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 pt-2">
          {section.steps.map((step) => (
            <Card
              key={step.step}
              className="border-border/70 bg-muted/20 p-4 transition hover:bg-muted/40"
            >
              <CardContent className="p-0 space-y-2">
                <div className="flex items-center gap-2">
                  <span
                    title={`${stepLabel} ${step.step}`}
                    aria-label={`${stepLabel} ${step.step}`}
                    className="flex size-6 shrink-0 items-center justify-center rounded-full bg-primary font-bold text-xs text-primary-foreground shadow-xs"
                  >
                    {step.step}
                  </span>
                  <h4 className="text-sm font-semibold text-foreground truncate">
                    {step.title}
                  </h4>
                </div>
                <p className="text-xs leading-relaxed text-muted-foreground">
                  {step.description}
                </p>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {/* Callout Box */}
      {section.callout && (
        <div
          className={cn(
            "rounded-2xl border p-4 sm:p-5 flex items-start gap-3.5 text-xs sm:text-sm leading-relaxed",
            section.callout.type === "info" &&
              "border-sky-500/25 bg-sky-500/10 text-sky-900 dark:text-sky-200",
            section.callout.type === "tip" &&
              "border-emerald-500/25 bg-emerald-500/10 text-emerald-900 dark:text-emerald-200",
            section.callout.type === "warning" &&
              "border-amber-500/25 bg-amber-500/10 text-amber-900 dark:text-amber-200",
          )}
        >
          {section.callout.type === "info" && (
            <Info size={20} className="shrink-0 text-sky-600 dark:text-sky-400 mt-0.5" />
          )}
          {section.callout.type === "tip" && (
            <CheckCircle2 size={20} className="shrink-0 text-emerald-600 dark:text-emerald-400 mt-0.5" />
          )}
          {section.callout.type === "warning" && (
            <AlertTriangle size={20} className="shrink-0 text-amber-600 dark:text-amber-400 mt-0.5" />
          )}
          <div>
            {section.callout.title && (
              <p className="font-bold mb-1 text-foreground">
                {section.callout.title}
              </p>
            )}
            <p className="text-foreground/90">{section.callout.text}</p>
          </div>
        </div>
      )}
    </article>
  );
}
