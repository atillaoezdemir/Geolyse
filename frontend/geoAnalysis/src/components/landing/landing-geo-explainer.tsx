import { Search, Sparkles, CheckCircle2, XCircle, ArrowRight, Bot, Compass, Database } from "lucide-react";

interface LandingGeoExplainerProps {
  dict: {
    badge: string;
    title: string;
    subtitle: string;
    card_traditional_title: string;
    card_traditional_desc: string;
    card_traditional_bullet1: string;
    card_traditional_bullet2: string;
    card_traditional_bullet3: string;
    card_geo_title: string;
    card_geo_desc: string;
    card_geo_bullet1: string;
    card_geo_bullet2: string;
    card_geo_bullet3: string;
  };
}

export function LandingGeoExplainer({ dict }: LandingGeoExplainerProps) {
  return (
    <section id="what-is-geo" className="relative py-24 sm:py-32 overflow-hidden bg-muted/20">
      {/* Background ambient lighting */}
      <div className="pointer-events-none absolute inset-0 -z-10 flex items-center justify-center">
        <div className="h-[400px] w-[700px] rounded-full bg-[#f45d12]/5 blur-[120px]" />
      </div>

      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        {/* Section Header */}
        <div className="mx-auto max-w-3xl text-center">
          <div className="inline-flex items-center gap-2 rounded-full border border-primary/20 bg-primary/10 px-3.5 py-1.5 text-xs font-semibold text-primary">
            <Compass className="size-3.5" />
            <span>{dict.badge}</span>
          </div>
          <h2 className="mt-4 text-3xl sm:text-4xl lg:text-5xl font-extrabold tracking-tight text-foreground">
            {dict.title}
          </h2>
          <p className="mt-4 text-base sm:text-lg text-muted-foreground leading-relaxed">
            {dict.subtitle}
          </p>
        </div>

        {/* Comparison Grid */}
        <div className="mt-14 sm:mt-20 grid grid-cols-1 lg:grid-cols-2 gap-8 max-w-5xl mx-auto">
          
          {/* Card 1: Traditional SEO (The Past) */}
          <div className="relative rounded-2xl border border-border/70 bg-card p-6 sm:p-8 shadow-sm transition-all hover:border-border">
            <div className="flex items-center justify-between pb-6 border-b border-border/50">
              <div className="flex items-center gap-3">
                <div className="flex size-10 items-center justify-center rounded-xl bg-muted text-muted-foreground">
                  <Search className="size-5" />
                </div>
                <div>
                  <h3 className="text-lg font-bold text-foreground">{dict.card_traditional_title}</h3>
                  <span className="text-xs font-medium text-muted-foreground">Keyword-based algorithms</span>
                </div>
              </div>
              <span className="rounded-md bg-muted px-2.5 py-1 text-xs font-medium text-muted-foreground">
                SERP Top 10
              </span>
            </div>

            <p className="mt-5 text-sm text-muted-foreground leading-relaxed">
              {dict.card_traditional_desc}
            </p>

            {/* Bullets */}
            <ul className="mt-6 space-y-3.5 text-sm">
              <li className="flex items-start gap-3 text-muted-foreground">
                <XCircle className="size-4 shrink-0 text-amber-500/80 mt-0.5" />
                <span>{dict.card_traditional_bullet1}</span>
              </li>
              <li className="flex items-start gap-3 text-muted-foreground">
                <XCircle className="size-4 shrink-0 text-amber-500/80 mt-0.5" />
                <span>{dict.card_traditional_bullet2}</span>
              </li>
              <li className="flex items-start gap-3 text-muted-foreground">
                <XCircle className="size-4 shrink-0 text-amber-500/80 mt-0.5" />
                <span>{dict.card_traditional_bullet3}</span>
              </li>
            </ul>

            {/* Mock Traditional SERP snippet */}
            <div className="mt-8 rounded-xl border border-border/40 bg-muted/30 p-4 font-mono text-xs text-muted-foreground/80">
              <div className="text-blue-500 dark:text-blue-400 font-sans font-medium text-sm truncate">
                University Study Programs | Overview &amp; Requirements
              </div>
              <div className="text-[11px] text-emerald-600 dark:text-emerald-400 mt-0.5 truncate">
                https://thws.de/studiengaenge/uebersicht
              </div>
              <p className="mt-1 line-clamp-2 text-[11px]">
                Explore Bachelor and Master programs. Application deadlines, admission requirements, and campus information...
              </p>
            </div>
          </div>

          {/* Card 2: Generative Engine Optimization (GEO - The Present & Future) */}
          <div className="relative rounded-2xl border-2 border-primary/40 bg-card p-6 sm:p-8 shadow-xl shadow-primary/5 transition-all hover:border-primary/60">
            {/* Top highlight glow */}
            <div className="absolute -top-3 right-6 rounded-full bg-gradient-to-r from-[#f45d12] to-amber-500 px-3 py-0.5 text-[11px] font-bold text-white shadow-sm">
              Next-Gen Standard
            </div>

            <div className="flex items-center justify-between pb-6 border-b border-border/50">
              <div className="flex items-center gap-3">
                <div className="flex size-10 items-center justify-center rounded-xl bg-primary/10 text-primary">
                  <Bot className="size-5" />
                </div>
                <div>
                  <h3 className="text-lg font-bold text-foreground">{dict.card_geo_title}</h3>
                  <span className="text-xs font-medium text-primary">LLM Synthesis &amp; Retrieval</span>
                </div>
              </div>
              <span className="rounded-md bg-primary/10 px-2.5 py-1 text-xs font-medium text-primary">
                Perplexity &amp; ChatGPT
              </span>
            </div>

            <p className="mt-5 text-sm text-foreground/90 leading-relaxed font-medium">
              {dict.card_geo_desc}
            </p>

            {/* Bullets */}
            <ul className="mt-6 space-y-3.5 text-sm">
              <li className="flex items-start gap-3 text-foreground/90">
                <CheckCircle2 className="size-4 shrink-0 text-emerald-500 mt-0.5" />
                <span>{dict.card_geo_bullet1}</span>
              </li>
              <li className="flex items-start gap-3 text-foreground/90">
                <CheckCircle2 className="size-4 shrink-0 text-emerald-500 mt-0.5" />
                <span>{dict.card_geo_bullet2}</span>
              </li>
              <li className="flex items-start gap-3 text-foreground/90">
                <CheckCircle2 className="size-4 shrink-0 text-emerald-500 mt-0.5" />
                <span>{dict.card_geo_bullet3}</span>
              </li>
            </ul>

            {/* Mock Generative AI Synthesis snippet */}
            <div className="mt-8 rounded-xl border border-primary/25 bg-primary/5 p-4 text-xs">
              <div className="flex items-center gap-2 text-primary font-semibold text-xs mb-1.5">
                <Sparkles className="size-3.5" />
                <span>Synthesized AI Answer &amp; Cited Sources</span>
              </div>
              <p className="text-foreground/90 text-xs leading-relaxed italic">
                &quot;According to the official THWS educational knowledge graph, the Artificial Intelligence program offers specialized research labs in robotics [1] and dual study tracks [2]...&quot;
              </p>
              <div className="mt-2.5 flex items-center gap-2 pt-2 border-t border-primary/20">
                <span className="inline-flex items-center gap-1 rounded bg-background px-2 py-0.5 text-[10px] font-mono font-medium text-foreground shadow-2xs">
                  [1] thws.de/ai/curriculum
                </span>
                <span className="inline-flex items-center gap-1 rounded bg-background px-2 py-0.5 text-[10px] font-mono font-medium text-foreground shadow-2xs">
                  [2] schema.org/Course
                </span>
              </div>
            </div>

          </div>

        </div>

        {/* Informative Transition Banner */}
        <div className="mt-14 max-w-4xl mx-auto rounded-xl border border-border/60 bg-muted/30 p-6 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="flex size-10 shrink-0 items-center justify-center rounded-lg bg-primary/10 text-primary">
              <Database className="size-5" />
            </div>
            <div>
              <p className="text-sm font-semibold text-foreground">Why Higher Education Needs GEO</p>
              <p className="text-xs text-muted-foreground mt-0.5">
                Over 64% of prospective tech and business students now consult AI answer engines before university portals.
              </p>
            </div>
          </div>
          <a
            href="#features"
            className="inline-flex shrink-0 items-center gap-1.5 text-xs font-semibold text-primary hover:underline"
          >
            <span>See how GEOlyse solves this</span>
            <ArrowRight className="size-3.5" />
          </a>
        </div>

      </div>
    </section>
  );
}
