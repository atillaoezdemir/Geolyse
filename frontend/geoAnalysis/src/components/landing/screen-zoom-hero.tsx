"use client";

import { useRef, useState, useEffect } from "react";
import { motion, useMotionValue, useTransform, AnimatePresence } from "framer-motion";
import { ArrowDown, LogIn, ChevronDown } from "lucide-react";
import Link from "next/link";

interface ScreenZoomHeroProps {
  locale: string;
  isDe: boolean;
}

export function ScreenZoomHero({ locale, isDe }: ScreenZoomHeroProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const [termIndex, setTermIndex] = useState(0);

  // Meaningful, grammatically correct rotating terms
  const rotatingTerms = isDe
    ? [
        "KI-Sichtbarkeit",
        "generativen Suche",
        "akademischen Zitation",
        "digitalen Reputation",
      ]
    : [
        "AI Search Visibility",
        "Generative Search",
        "Academic Citations",
        "Campus Discovery",
      ];

  // Rotate terms continuously every 2.6s
  useEffect(() => {
    const interval = setInterval(() => {
      setTermIndex((prev) => (prev + 1) % rotatingTerms.length);
    }, 2600);
    return () => clearInterval(interval);
  }, [rotatingTerms.length]);

  // Ensure continuous video playback
  useEffect(() => {
    const video = videoRef.current;
    if (video) {
      video.play().catch(() => {});
    }
  }, []);

  // Keep the hero independent from Framer Motion's viewport scroll container.
  // `useScroll({ target })` measures the browser document as a static container
  // in development and can race an in-page anchor jump. This lightweight
  // calculation uses the same 0..1 progress without owning browser scrolling.
  const scrollYProgress = useMotionValue(0);

  useEffect(() => {
    const updateProgress = () => {
      const container = containerRef.current;
      if (!container) return;

      const start = container.offsetTop;
      const scrollRange = Math.max(1, container.offsetHeight - window.innerHeight);
      const rawProgress = (window.scrollY - start) / scrollRange;
      const progress = Math.min(1, Math.max(0, rawProgress));

      scrollYProgress.set(progress);
    };

    updateProgress();
    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress);
    return () => {
      window.removeEventListener("scroll", updateProgress);
      window.removeEventListener("resize", updateProgress);
    };
  }, [scrollYProgress]);

  // ZOOM DIRECTLY INTO THE LAPTOP SCREEN:
  // Smoothly scales and centers the laptop screen without dead scroll zones
  const videoScale = useTransform(scrollYProgress, [0, 0.88], [1, 5.2]);
  const videoX = useTransform(scrollYProgress, [0, 0.88], ["0%", "26%"]);
  const videoY = useTransform(scrollYProgress, [0, 0.88], ["0%", "-18%"]);

  // Intro text gently fades out as user scrolls
  const introUiOpacity = useTransform(scrollYProgress, [0, 0.18], [1, 0]);
  const introUiY = useTransform(scrollYProgress, [0, 0.18], [0, -30]);

  const scrollToDive = () => {
    if (!containerRef.current) return;
    const target = containerRef.current.offsetTop + containerRef.current.offsetHeight * 0.75;
    window.scrollTo({ top: target, behavior: "smooth" });
  };

  return (
    <div
      ref={containerRef}
      className="relative h-[230vh] w-full bg-[#f8fafc] text-slate-900 dark:bg-[#050709] dark:text-white transition-colors"
      style={{ position: "relative" }}
    >
      
      {/* STICKY FULLSCREEN VIEWPORT (100vh) */}
      <div className="sticky top-0 h-screen w-full overflow-hidden flex flex-col justify-between p-3 sm:p-6 lg:p-8">
        
        {/* 1. CINEMATIC VIDEO - Live Continuous Loop + Smooth Scroll Zoom into Laptop */}
        <div className="absolute inset-0 pointer-events-none z-0 overflow-hidden flex items-center justify-center bg-slate-950 dark:bg-[#050709]">
          <motion.div
            style={{
              scale: videoScale,
              x: videoX,
              y: videoY,
              transformOrigin: "22% 70%", // Directly anchored on the laptop screen
            }}
            className="relative h-full w-full flex items-center justify-center"
          >
            <video
              ref={videoRef}
              src="/videos/hero-zoom.mp4"
              autoPlay
              loop
              muted
              playsInline
              preload="auto"
              className="h-full w-full object-cover filter contrast-105 brightness-100"
            />
          </motion.div>

          {/* Subtle natural vignette - keeps video bright and clear in the center */}
          <div className="pointer-events-none absolute inset-0 bg-radial-[ellipse_at_center,_var(--tw-gradient-stops)] from-transparent via-transparent to-black/60" />
          {/* Seamless, elegant bottom fade - slender and subtle */}
          <div className="pointer-events-none absolute inset-x-0 bottom-0 h-20 bg-gradient-to-t from-[#f8fafc]/90 via-[#f8fafc]/30 to-transparent dark:from-[#050709]/90 dark:via-[#050709]/30 dark:to-transparent z-20" />
        </div>

        {/* Top spacer to balance the flex-col justify-between layout under the fixed navbar */}
        <div className="h-16 w-full pointer-events-none" />

        {/* 3. INTRO HERO UI: Clean Direct Typography (No box / No glass card) */}
        <motion.div
          style={{ opacity: introUiOpacity, y: introUiY }}
          className="relative z-30 flex flex-col items-center text-center px-4 max-w-4xl mx-auto my-auto pointer-events-auto"
        >
          {/* Main Headline with Clean Dynamic Word Rotation */}
          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-black tracking-[-0.05em] text-white leading-[1.15] drop-shadow-[0_4px_24px_rgba(0,0,0,0.85)]">
            <span>{isDe ? "Die Zukunft der " : "The Future of "}</span>
            <span className="inline-block relative min-h-[1.2em]">
              <AnimatePresence mode="wait" initial={false}>
                <motion.span
                  key={termIndex}
                  initial={{ opacity: 0, y: 18 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -18 }}
                  transition={{ duration: 0.35, ease: "easeOut" }}
                  className="inline-block font-black text-transparent bg-clip-text bg-gradient-to-r from-[#f45d12] via-amber-400 to-[#e1e0cc]"
                >
                  {rotatingTerms[termIndex]}
                </motion.span>
              </AnimatePresence>
            </span>
            <br />
            <span>{isDe ? "für Hochschulen." : "for Higher Education."}</span>
          </h1>

          <p className="mt-5 max-w-2xl text-sm sm:text-base lg:text-lg text-white/95 leading-relaxed font-normal drop-shadow-[0_2px_12px_rgba(0,0,0,0.85)]">
            {isDe
              ? "Wir analysieren und optimieren Hochschul-Websites, damit KI-Suchmaschinen wie Perplexity, ChatGPT und Gemini Ihre Studiengänge mit höchster Autorität zitieren."
              : "Auditing and optimizing university websites so AI search engines like Perplexity, ChatGPT, and Gemini cite your academic programs with maximum authority."}
          </p>

          {/* Action Buttons */}
          <div className="mt-8 flex items-center gap-4 flex-wrap justify-center">
            <button
              type="button"
              onClick={scrollToDive}
              className="group inline-flex items-center gap-2.5 rounded-full bg-[#f45d12] hover:bg-[#e0520d] py-3 px-7 text-sm sm:text-base font-bold text-white shadow-xl shadow-[#f45d12]/30 transition-all hover:scale-105 cursor-pointer"
            >
              <span>{isDe ? "Vorschau erkunden" : "Explore Preview"}</span>
              <ArrowDown className="size-4 group-hover:translate-y-1 transition-transform" />
            </button>

            <Link
              href={`/${locale}/auth/login`}
              className="inline-flex items-center gap-2 rounded-full border border-slate-300/80 bg-white/80 text-slate-900 hover:bg-white dark:border-white/20 dark:bg-black/55 dark:text-[#e1e0cc] dark:hover:bg-white/10 py-3 px-6 text-sm sm:text-base font-semibold backdrop-blur-md transition-colors shadow-lg"
            >
              <LogIn className="size-4 text-[#f45d12]" />
              <span>{isDe ? "Zur Plattform" : "Enter Platform"}</span>
            </Link>
          </div>
        </motion.div>

        {/* 4. SCROLL PROMPT AT BOTTOM */}
        <motion.div
          style={{ opacity: introUiOpacity }}
          className="relative z-30 flex flex-col items-center justify-center pb-2 text-white/80 text-xs font-mono pointer-events-none drop-shadow-md"
        >
          <span className="text-[11px] tracking-widest uppercase mb-1 drop-shadow-sm">
            {isDe ? "Nach unten scrollen zur Vorschau" : "Scroll down to explore preview"}
          </span>
          <ChevronDown className="size-4 animate-bounce text-[#f45d12]" />
        </motion.div>

      </div>

    </div>
  );
}
