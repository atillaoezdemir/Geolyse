"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ArrowRight, Sparkles, LogIn, Compass } from "lucide-react";
import Link from "next/link";
import { Button } from "@/components/ui/button";

export interface AnimatedHeroProps {
  titles: string[];
  eyebrowBadge?: string;
  headlinePrefix: string;
  description: string;
  primaryCtaLabel: string;
  primaryCtaHref: string;
  secondaryCtaLabel: string;
  secondaryCtaHref: string;
}

export function AnimatedHero({
  titles,
  eyebrowBadge = "Generative Engine Optimization (GEO)",
  headlinePrefix,
  description,
  primaryCtaLabel,
  primaryCtaHref,
  secondaryCtaLabel,
  secondaryCtaHref,
}: AnimatedHeroProps) {
  const [titleNumber, setTitleNumber] = useState(0);

  useEffect(() => {
    if (!titles.length) return;
    const timeoutId = setTimeout(() => {
      setTitleNumber((prev) => (prev === titles.length - 1 ? 0 : prev + 1));
    }, 2400);
    return () => clearTimeout(timeoutId);
  }, [titleNumber, titles.length]);

  return (
    <div className="relative w-full overflow-hidden border-b border-border/40">
      {/* Digital Scan Ambient Background */}
      <div className="pointer-events-none absolute inset-0 z-0 overflow-hidden">
        {/* Layered Glassmorphic & Vignette Overlays */}
        <div className="absolute inset-0 bg-gradient-to-b from-background/95 via-background/75 to-background" />
        <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_top,rgba(244,93,18,0.14),transparent_65%)]" />
        <div className="absolute inset-0 bg-[linear-gradient(to_right,#8080800a_1px,transparent_1px),linear-gradient(to_bottom,#8080800a_1px,transparent_1px)] bg-[size:32px_32px] [mask-image:radial-gradient(ellipse_60%_50%_at_50%_40%,#000_70%,transparent_100%)]" />
      </div>

      {/* Hero Content Container */}
      <div className="relative z-10 container mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex flex-col items-center justify-center py-20 sm:py-28 lg:py-36 text-center">
          
          {/* Eyebrow Launch Pill */}
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, ease: "easeOut" }}
            className="mb-6 inline-flex items-center gap-2 rounded-full border border-primary/25 bg-primary/10 px-3.5 py-1.5 text-xs font-semibold text-primary shadow-xs backdrop-blur-md"
          >
            <Sparkles className="h-3.5 w-3.5 text-[#f45d12] animate-pulse" />
            <span>{eyebrowBadge}</span>
            <span className="h-1 w-1 rounded-full bg-primary" />
            <span className="text-[11px] font-medium text-foreground/75">THWS Edition</span>
          </motion.div>

          {/* Headline with Rotating Words */}
          <div className="flex max-w-4xl flex-col items-center gap-3">
            <h1 className="text-4xl sm:text-6xl lg:text-7xl font-extrabold tracking-tight text-foreground leading-[1.15]">
              <span>{headlinePrefix}</span>
              <span className="relative mt-1 block h-[1.35em] w-full overflow-hidden text-center">
                <AnimatePresence mode="wait">
                  <motion.span
                    key={titleNumber}
                    className="absolute inset-x-0 font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-[#f45d12] via-amber-500 to-[#e65210] drop-shadow-xs"
                    initial={{ opacity: 0, y: 40 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -40 }}
                    transition={{ type: "spring", stiffness: 120, damping: 14 }}
                  >
                    {titles[titleNumber] || titles[0]}
                  </motion.span>
                </AnimatePresence>
              </span>
            </h1>

            {/* Description */}
            <p className="mt-4 max-w-2xl text-base sm:text-lg lg:text-xl text-muted-foreground leading-relaxed font-normal">
              {description}
            </p>
          </div>

          {/* Action Buttons */}
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
            className="mt-8 sm:mt-10 flex flex-col sm:flex-row items-center gap-3.5 w-full sm:w-auto"
          >
            <Button asChild size="lg" className="w-full sm:w-auto gap-2.5 shadow-md shadow-primary/20">
              <Link href={primaryCtaHref}>
                <LogIn className="h-4 w-4" />
                <span>{primaryCtaLabel}</span>
                <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-1" />
              </Link>
            </Button>

            <Button asChild size="lg" variant="outline" className="w-full sm:w-auto gap-2">
              <Link href={secondaryCtaHref}>
                <Compass className="h-4 w-4 text-primary" />
                <span>{secondaryCtaLabel}</span>
              </Link>
            </Button>
          </motion.div>

          {/* Quick Metrics Bar */}
          <div className="mt-14 sm:mt-18 grid grid-cols-2 sm:grid-cols-4 gap-4 sm:gap-8 max-w-3xl w-full border-t border-border/60 pt-8 text-left">
            <div>
              <p className="text-2xl sm:text-3xl font-bold tracking-tight text-foreground font-mono">100%</p>
              <p className="text-xs text-muted-foreground mt-0.5">LLM & GEO Readiness</p>
            </div>
            <div>
              <p className="text-2xl sm:text-3xl font-bold tracking-tight text-foreground font-mono">Schema</p>
              <p className="text-xs text-muted-foreground mt-0.5">Automated JSON-LD</p>
            </div>
            <div>
              <p className="text-2xl sm:text-3xl font-bold tracking-tight text-foreground font-mono">THWS</p>
              <p className="text-xs text-muted-foreground mt-0.5">Degree & Research Crawl</p>
            </div>
            <div>
              <p className="text-2xl sm:text-3xl font-bold tracking-tight text-foreground font-mono">AI Bot</p>
              <p className="text-xs text-muted-foreground mt-0.5">Interactive GEObot</p>
            </div>
          </div>

        </div>
      </div>
    </div>
  );
}
