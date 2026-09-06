import {
  Globe,
  BarChart3,
  Bot,
  Code2,
  GitCompare,
  Check,
  Cpu,
  FileText,
  Sparkles,
} from "lucide-react";

interface LandingFeaturesProps {
  dict: {
    badge: string;
    title: string;
    subtitle: string;
    audit_title: string;
    audit_desc: string;
    score_title: string;
    score_desc: string;
    copilot_title: string;
    copilot_desc: string;
    schema_title: string;
    schema_desc: string;
    benchmark_title: string;
    benchmark_desc: string;
  };
}

export function LandingFeatures({ dict }: LandingFeaturesProps) {
  return (
    <section id="features" className="py-24 sm:py-32 border-t border-border/40 relative">
      <div className="container mx-auto px-4 sm:px-6 lg:px-8">
        
        {/* Section Header */}
        <div className="mx-auto max-w-3xl text-center">
          <div className="inline-flex items-center gap-2 rounded-full border border-primary/20 bg-primary/10 px-3.5 py-1.5 text-xs font-semibold text-primary">
            <Cpu className="size-3.5" />
            <span>{dict.badge}</span>
          </div>
          <h2 className="mt-4 text-3xl sm:text-4xl lg:text-5xl font-extrabold tracking-tight text-foreground">
            {dict.title}
          </h2>
          <p className="mt-4 text-base sm:text-lg text-muted-foreground leading-relaxed">
            {dict.subtitle}
          </p>
        </div>

        {/* Bento Grid */}
        <div className="mt-16 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 max-w-6xl mx-auto">
          
          {/* Feature 1: Crawl & Audit */}
          <div className="relative rounded-2xl border border-border/60 bg-card p-6 sm:p-7 shadow-sm transition-all hover:border-border hover:shadow-md flex flex-col justify-between">
            <div>
              <div className="flex size-11 items-center justify-center rounded-xl bg-blue-500/10 text-blue-500">
                <Globe className="size-5" />
              </div>
              <h3 className="mt-5 text-lg font-bold text-foreground">{dict.audit_title}</h3>
              <p className="mt-2 text-sm text-muted-foreground leading-relaxed">
                {dict.audit_desc}
              </p>
            </div>
            {/* Visual Mini Preview */}
            <div className="mt-6 rounded-xl border border-border/40 bg-muted/40 p-3 space-y-2 font-mono text-xs">
              <div className="flex items-center justify-between text-muted-foreground">
                <span className="flex items-center gap-1.5">
                  <FileText className="size-3.5 text-primary" />
                  <span>Module_Handbook_2026.pdf</span>
                </span>
                <span className="text-[10px] text-emerald-500 font-semibold">Indexed</span>
              </div>
              <div className="w-full bg-border/60 rounded-full h-1.5 overflow-hidden">
                <div className="bg-primary h-full w-[88%]" />
              </div>
            </div>
          </div>

          {/* Feature 2: 0-100 GEO Score (Featured Spanning Card) */}
          <div className="relative rounded-2xl border-2 border-primary/30 bg-gradient-to-br from-card via-card to-primary/5 p-6 sm:p-7 shadow-md transition-all hover:border-primary/50 flex flex-col justify-between">
            <div>
              <div className="flex items-center justify-between">
                <div className="flex size-11 items-center justify-center rounded-xl bg-[#f45d12]/10 text-[#f45d12]">
                  <BarChart3 className="size-5" />
                </div>
                <span className="rounded-full bg-primary/10 px-2.5 py-0.5 text-xs font-semibold text-primary">
                  Proprietary
                </span>
              </div>
              <h3 className="mt-5 text-lg font-bold text-foreground">{dict.score_title}</h3>
              <p className="mt-2 text-sm text-muted-foreground leading-relaxed">
                {dict.score_desc}
              </p>
            </div>
            {/* Score Ring / Bar Preview */}
            <div className="mt-6 flex items-center justify-between rounded-xl border border-primary/20 bg-background/80 p-4">
              <div>
                <p className="text-3xl font-extrabold tracking-tight text-foreground font-mono">87<span className="text-sm font-normal text-muted-foreground">/100</span></p>
                <p className="text-xs text-emerald-500 font-medium mt-0.5">High AI Citation Probability</p>
              </div>
              <div className="flex flex-col gap-1 text-[11px] text-muted-foreground">
                <span className="flex items-center gap-1"><Check className="size-3 text-emerald-500" /> AI Discoverability</span>
                <span className="flex items-center gap-1"><Check className="size-3 text-emerald-500" /> Schema Integrity</span>
                <span className="flex items-center gap-1"><Check className="size-3 text-emerald-500" /> Entity Knowledge</span>
              </div>
            </div>
          </div>

          {/* Feature 3: GEObot Copilot */}
          <div className="relative rounded-2xl border border-border/60 bg-card p-6 sm:p-7 shadow-sm transition-all hover:border-border hover:shadow-md flex flex-col justify-between">
            <div>
              <div className="flex size-11 items-center justify-center rounded-xl bg-purple-500/10 text-purple-500">
                <Bot className="size-5" />
              </div>
              <h3 className="mt-5 text-lg font-bold text-foreground">{dict.copilot_title}</h3>
              <p className="mt-2 text-sm text-muted-foreground leading-relaxed">
                {dict.copilot_desc}
              </p>
            </div>
            {/* Chat snippet preview */}
            <div className="mt-6 rounded-xl border border-border/40 bg-muted/30 p-3 text-xs space-y-2">
              <div className="flex items-center gap-1.5 text-primary font-semibold text-[11px]">
                <Sparkles className="size-3" />
                <span>GEObot Suggestion</span>
              </div>
              <p className="text-muted-foreground line-clamp-2">
                &quot;Add CourseInstance schema to the Bachelor AI page to increase Gemini course retrieval by +32%.&quot;
              </p>
            </div>
          </div>

          {/* Feature 4: Automated Schema Solutions */}
          <div className="relative rounded-2xl border border-border/60 bg-card p-6 sm:p-7 shadow-sm transition-all hover:border-border hover:shadow-md flex flex-col justify-between">
            <div>
              <div className="flex size-11 items-center justify-center rounded-xl bg-amber-500/10 text-amber-500">
                <Code2 className="size-5" />
              </div>
              <h3 className="mt-5 text-lg font-bold text-foreground">{dict.schema_title}</h3>
              <p className="mt-2 text-sm text-muted-foreground leading-relaxed">
                {dict.schema_desc}
              </p>
            </div>
            {/* Code Snippet Preview */}
            <div className="mt-6 rounded-xl border border-border/40 bg-slate-950 p-3 font-mono text-[11px] text-slate-300">
              <span className="text-amber-400">&quot;@type&quot;</span>: <span className="text-emerald-400">&quot;Course&quot;</span>,
              <br />
              <span className="text-amber-400">&quot;provider&quot;</span>: &#123; <span className="text-amber-400">&quot;name&quot;</span>: <span className="text-emerald-400">&quot;THWS&quot;</span> &#125;
            </div>
          </div>

          {/* Feature 5: Peer Benchmarking (Spans 2 cols on lg) */}
          <div className="relative rounded-2xl border border-border/60 bg-card p-6 sm:p-7 shadow-sm transition-all hover:border-border hover:shadow-md flex flex-col justify-between lg:col-span-2">
            <div>
              <div className="flex size-11 items-center justify-center rounded-xl bg-emerald-500/10 text-emerald-500">
                <GitCompare className="size-5" />
              </div>
              <h3 className="mt-5 text-lg font-bold text-foreground">{dict.benchmark_title}</h3>
              <p className="mt-2 text-sm text-muted-foreground leading-relaxed">
                {dict.benchmark_desc}
              </p>
            </div>
            {/* Benchmark Bars */}
            <div className="mt-6 grid grid-cols-1 sm:grid-cols-3 gap-3">
              <div className="rounded-xl border border-primary/30 bg-primary/5 p-3">
                <p className="text-xs text-primary font-semibold">Your University</p>
                <p className="text-xl font-bold font-mono mt-1 text-foreground">87.4%</p>
                <div className="w-full bg-primary/20 rounded-full h-1.5 mt-2">
                  <div className="bg-primary h-full w-[87%]" />
                </div>
              </div>
              <div className="rounded-xl border border-border/40 bg-muted/20 p-3">
                <p className="text-xs text-muted-foreground font-semibold">Peer Cluster A</p>
                <p className="text-xl font-bold font-mono mt-1 text-foreground">72.1%</p>
                <div className="w-full bg-border rounded-full h-1.5 mt-2">
                  <div className="bg-muted-foreground/50 h-full w-[72%]" />
                </div>
              </div>
              <div className="rounded-xl border border-border/40 bg-muted/20 p-3">
                <p className="text-xs text-muted-foreground font-semibold">National Average</p>
                <p className="text-xl font-bold font-mono mt-1 text-foreground">58.9%</p>
                <div className="w-full bg-border rounded-full h-1.5 mt-2">
                  <div className="bg-muted-foreground/30 h-full w-[58%]" />
                </div>
              </div>
            </div>
          </div>

        </div>

      </div>
    </section>
  );
}
