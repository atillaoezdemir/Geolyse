"use client";

import { useRef, useState, useEffect, useTransition } from "react";
import { motion, useScroll, useTransform } from "framer-motion";
import { ArrowDown, LogIn, Moon, Sun, Scan, Sparkles, ChevronDown } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useTheme } from "next-themes";
import { cn } from "@/lib/utils";

interface MicroscopeZoomHeroProps {
  locale: string;
  isDe: boolean;
}

export function MicroscopeZoomHero({ locale, isDe }: MicroscopeZoomHeroProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const router = useRouter();
  const { resolvedTheme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);
  const [activeLocale, setActiveLocale] = useState(locale);
  const [, startTransition] = useTransition();

  useEffect(() => {
    setMounted(true);
    setActiveLocale(locale);
  }, [locale]);

  const isDark = mounted && resolvedTheme === "dark";

  const handleToggleTheme = () => {
    const next = resolvedTheme === "dark" ? "light" : "dark";
    setTheme(next);
    document.cookie = `geolyse_theme=${next}; path=/; max-age=31536000; SameSite=Lax`;
    document.cookie = `theme=${next}; path=/; max-age=31536000; SameSite=Lax`;
    if (next === "dark") {
      document.documentElement.classList.add("dark");
      document.documentElement.style.colorScheme = "dark";
      document.documentElement.style.backgroundColor = "#101820";
    } else {
      document.documentElement.classList.remove("dark");
      document.documentElement.style.colorScheme = "light";
      document.documentElement.style.backgroundColor = "#f3f6f9";
    }
  };

  const switchLocale = (nextLocale: "de" | "en") => {
    if (nextLocale === activeLocale) return;
    setActiveLocale(nextLocale);
    startTransition(() => {
      router.replace(`/${nextLocale}`, { scroll: false });
    });
  };

  // Scroll tracking across the tall 300vh track
  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start start", "end end"],
  });

  // Camera zoom directly targeting the ocular eyepiece (at roughly x: 50%, y: 18% of SVG)
  // Scale of the microscope starts at 1, then rockets to 36x as user scrolls through the lens!
  const microscopeScale = useTransform(scrollYProgress, [0, 0.2, 0.65, 0.88], [1, 1.2, 14, 38]);
  const microscopeY = useTransform(scrollYProgress, [0, 0.2, 0.65, 0.88], ["0%", "8%", "180%", "360%"]);
  const microscopeOpacity = useTransform(scrollYProgress, [0.72, 0.88], [1, 0]);

  // Optical chromatic aberration & lens glow inside the eyepiece
  const lensGlowOpacity = useTransform(scrollYProgress, [0.25, 0.55, 0.82, 0.95], [0, 0.8, 1, 0]);
  const lensPortalScale = useTransform(scrollYProgress, [0.55, 0.88], [0.2, 2.5]);

  // HUD and typography fades
  const introUiOpacity = useTransform(scrollYProgress, [0, 0.22], [1, 0]);
  const introUiY = useTransform(scrollYProgress, [0, 0.22], [0, -30]);

  // Deep dive status text shown during zoom
  const zoomStageTextOpacity = useTransform(scrollYProgress, [0.25, 0.45, 0.65, 0.82], [0, 1, 1, 0]);

  // Reveal the microscopic data universe underneath as you emerge from the lens
  const worldRevealOpacity = useTransform(scrollYProgress, [0.75, 0.95], [0, 1]);
  const worldRevealScale = useTransform(scrollYProgress, [0.75, 0.98], [0.85, 1]);

  const scrollToDive = () => {
    if (!containerRef.current) return;
    const target = containerRef.current.offsetTop + containerRef.current.offsetHeight * 0.95;
    window.scrollTo({ top: target, behavior: "smooth" });
  };

  return (
    <div ref={containerRef} className="relative h-[280vh] w-full bg-[#050709] text-white">
      
      {/* STICKY VIEWPORT (100vh): Stays locked on screen during the scroll dive */}
      <div className="sticky top-0 h-screen w-full overflow-hidden flex flex-col justify-between p-3 sm:p-5 lg:p-7">
        
        {/* Ambient Dark Gradients & Digital Vignette */}
        <div className="pointer-events-none absolute inset-0 bg-radial-[ellipse_at_center,_var(--tw-gradient-stops)] from-transparent via-[#050709]/50 to-[#050709]/95 z-10" />
        <div
          className="pointer-events-none absolute inset-0 opacity-20 mix-blend-overlay z-10"
          style={{
            backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.08'/%3E%3C/svg%3E")`,
          }}
        />

        {/* 1. FLOATING TOP NAVBAR */}
        <header className="relative z-40 w-full flex justify-center">
          <div className="inline-flex items-center gap-3 sm:gap-6 md:gap-8 rounded-full border border-white/15 bg-black/75 px-4 py-2 sm:px-6 sm:py-2.5 shadow-2xl backdrop-blur-2xl">
            
            {/* Live Indicator + Brand */}
            <div className="flex items-center gap-2 mr-1">
              <span className="relative flex size-2.5">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-[#f45d12] opacity-75" />
                <span className="relative inline-flex size-2.5 rounded-full bg-[#f45d12]" />
              </span>
              <span className="text-[12px] font-bold tracking-widest text-[#e1e0cc] uppercase font-mono">
                GEOlyse
              </span>
            </div>

            {/* Quick Links */}
            <nav className="hidden md:flex items-center gap-6 text-xs font-medium text-[#e1e0cc]/75">
              <a href="#what-is-geo" className="hover:text-[#e1e0cc] transition-colors">
                {isDe ? "GEO Paradigma" : "GEO Science"}
              </a>
              <a href="#lab" className="hover:text-[#e1e0cc] transition-colors">
                {isDe ? "Mikroskop Linse" : "Microscope Lens"}
              </a>
              <a href="#features" className="hover:text-[#e1e0cc] transition-colors">
                {isDe ? "Architektur" : "Architecture"}
              </a>
              <a href="#contact" className="hover:text-[#e1e0cc] transition-colors">
                {isDe ? "THWS Kontakt" : "THWS Research"}
              </a>
            </nav>

            {/* Theme + Language + Sign In Controls */}
            <div className="flex items-center gap-2 border-l border-white/15 pl-3 sm:pl-4">
              <button
                type="button"
                onClick={handleToggleTheme}
                className="flex size-7 items-center justify-center rounded-full text-white/70 hover:text-white hover:bg-white/10 transition-colors"
                aria-label={isDe ? "Design wechseln" : "Toggle Theme"}
              >
                {isDark ? <Sun className="size-3.5" /> : <Moon className="size-3.5" />}
              </button>

              <div className="flex items-center rounded-full bg-white/10 p-0.5 text-[10px] font-mono">
                {(["de", "en"] as const).map((lang) => (
                  <button
                    key={lang}
                    type="button"
                    onClick={() => switchLocale(lang)}
                    className={cn(
                      "px-2 py-0.5 rounded-full transition-colors",
                      activeLocale === lang ? "bg-[#f45d12] text-white font-bold" : "text-white/60 hover:text-white",
                    )}
                  >
                    {lang.toUpperCase()}
                  </button>
                ))}
              </div>

              <Link
                href={`/${locale}/auth/login`}
                className="ml-1 inline-flex items-center gap-1.5 rounded-full bg-white text-black hover:bg-[#f45d12] hover:text-white px-3.5 py-1 text-xs font-bold transition-all shadow-md"
              >
                <LogIn className="size-3.5" />
                <span className="hidden sm:inline">{isDe ? "Anmelden" : "Sign In"}</span>
              </Link>
            </div>

          </div>
        </header>

        {/* 2. THE REAL LABORATORY MICROSCOPE (ZOOMING THROUGH OCULAR EYEPIECE) */}
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none z-20 overflow-hidden">
          
          <motion.div
            style={{
              scale: microscopeScale,
              y: microscopeY,
              opacity: microscopeOpacity,
              transformOrigin: "50% 16%", // Exact position of ocular lens aperture!
            }}
            className="relative w-full max-w-[560px] sm:max-w-[680px] lg:max-w-[760px] aspect-[4/5] flex items-center justify-center"
          >
            {/* Photorealistic Metallic Vector Microscope */}
            <svg
              viewBox="0 0 500 620"
              className="w-full h-full drop-shadow-[0_25px_60px_rgba(0,0,0,0.9)]"
              fill="none"
              xmlns="http://www.w3.org/2000/svg"
            >
              <defs>
                {/* Shaders & Gradients */}
                <linearGradient id="metalDark" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stopColor="#2c333a" />
                  <stop offset="40%" stopColor="#15191d" />
                  <stop offset="100%" stopColor="#0b0e11" />
                </linearGradient>

                <linearGradient id="chromeGloss" x1="0" y1="0" x2="1" y2="0">
                  <stop offset="0%" stopColor="#7a8590" />
                  <stop offset="25%" stopColor="#ffffff" />
                  <stop offset="50%" stopColor="#4c5660" />
                  <stop offset="75%" stopColor="#cfd7de" />
                  <stop offset="100%" stopColor="#303840" />
                </linearGradient>

                <linearGradient id="brassAccent" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stopColor="#f45d12" />
                  <stop offset="50%" stopColor="#e5a13c" />
                  <stop offset="100%" stopColor="#b43b07" />
                </linearGradient>

                <radialGradient id="lensGlass" cx="50%" cy="50%" r="50%">
                  <stop offset="0%" stopColor="#48c6ef" stopOpacity="0.9" />
                  <stop offset="40%" stopColor="#6f86d6" stopOpacity="0.75" />
                  <stop offset="75%" stopColor="#f45d12" stopOpacity="0.5" />
                  <stop offset="100%" stopColor="#0b1118" stopOpacity="0.95" />
                </radialGradient>

                <radialGradient id="specimenGlow" cx="50%" cy="50%" r="50%">
                  <stop offset="0%" stopColor="#f45d12" stopOpacity="0.95" />
                  <stop offset="50%" stopColor="#f45d12" stopOpacity="0.3" />
                  <stop offset="100%" stopColor="transparent" />
                </radialGradient>

                <filter id="glassBlur">
                  <feGaussianBlur stdDeviation="2" />
                </filter>
              </defs>

              {/* === 1. SOLID CAST-IRON BASE & FOOT === */}
              <ellipse cx="250" cy="580" rx="170" ry="24" fill="#0b0e11" stroke="#252c33" strokeWidth="2" />
              <path
                d="M 120 575 C 130 520 180 505 250 505 C 320 505 370 520 380 575 Z"
                fill="url(#metalDark)"
                stroke="#37414b"
                strokeWidth="1.5"
              />
              {/* Foot Rubber Dampers */}
              <rect x="130" y="585" width="35" height="12" rx="4" fill="#111417" />
              <rect x="335" y="585" width="35" height="12" rx="4" fill="#111417" />
              
              {/* Illuminator Light Housing on Base */}
              <ellipse cx="250" cy="515" rx="44" ry="14" fill="#1c2126" stroke="#37414b" />
              <ellipse cx="250" cy="514" rx="32" ry="9" fill="url(#specimenGlow)" />
              {/* Vertical Light Beam emanating upward toward condenser */}
              <polygon points="230,510 270,510 262,380 238,380" fill="url(#specimenGlow)" opacity="0.35" />

              {/* === 2. HEAVY ERGONOMIC ARM (Curved Neck) === */}
              <path
                d="M 330 520 C 400 480 430 320 380 230 C 350 175 300 160 250 160 L 250 200 C 280 200 320 215 340 260 C 370 320 340 440 280 485 Z"
                fill="url(#metalDark)"
                stroke="#37414b"
                strokeWidth="2"
              />

              {/* Coarse & Fine Focus Knobs with Calibration Teeth */}
              <ellipse cx="360" cy="420" rx="26" ry="38" fill="url(#chromeGloss)" stroke="#1a1e22" strokeWidth="2" />
              <ellipse cx="360" cy="420" rx="14" ry="22" fill="url(#brassAccent)" />
              <line x1="360" y1="390" x2="360" y2="450" stroke="#101418" strokeWidth="2" />

              {/* === 3. SPECIMEN STAGE & CONDENSER === */}
              {/* Condenser unit below stage */}
              <rect x="232" y="380" width="36" height="28" rx="4" fill="url(#metalDark)" stroke="#2c333a" />
              <circle cx="250" cy="394" r="10" fill="url(#specimenGlow)" />

              {/* Mechanical Stage Platter */}
              <polygon points="150,370 350,370 330,388 170,388" fill="url(#metalDark)" stroke="#45505b" strokeWidth="1.5" />
              
              {/* Glass Microscope Slide on Stage with Glowing Specimen */}
              <rect x="200" y="367" width="100" height="6" rx="2" fill="rgba(255,255,255,0.7)" stroke="#88a0b5" strokeWidth="0.5" />
              <ellipse cx="250" cy="370" rx="16" ry="3" fill="#f45d12" />
              {/* Stage Specimen Clips */}
              <path d="M 210 367 L 225 365" stroke="url(#chromeGloss)" strokeWidth="2" strokeLinecap="round" />
              <path d="M 290 367 L 275 365" stroke="url(#chromeGloss)" strokeWidth="2" strokeLinecap="round" />

              {/* === 4. REVOLVING NOSEPIECE & OBJECTIVE LENSES === */}
              <path d="M 215 270 C 215 250 285 250 285 270 Z" fill="url(#chromeGloss)" stroke="#222" />
              {/* Left Objective Lens (4x) */}
              <polygon points="220,270 232,270 230,315 222,315" fill="url(#metalDark)" stroke="#444" />
              <rect x="221" y="305" width="10" height="3" fill="#48c6ef" />
              
              {/* Center Active Objective Lens (100x Oil Immersion - Focusing on Slide) */}
              <polygon points="242,270 258,270 256,335 244,335" fill="url(#chromeGloss)" stroke="#1a1e22" strokeWidth="1" />
              <rect x="243" y="322" width="14" height="4" fill="url(#brassAccent)" />
              <ellipse cx="250" cy="335" rx="5" ry="1.5" fill="#f45d12" />

              {/* Right Objective Lens (40x) */}
              <polygon points="268,270 280,270 278,315 270,315" fill="url(#metalDark)" stroke="#444" />
              <rect x="269" y="305" width="10" height="3" fill="#f43f5e" />

              {/* === 5. OPTICAL HEAD TUBE & MONUMENTAL OCULAR EYEPIECE === */}
              {/* Angled observation tube */}
              <polygon points="230,175 270,175 264,120 236,120" fill="url(#metalDark)" stroke="#37414b" strokeWidth="1.5" />
              <rect x="232" y="115" width="36" height="8" rx="2" fill="url(#chromeGloss)" />

              {/* Top Eyepiece Cylinder */}
              <polygon points="234,115 266,115 268,75 232,75" fill="url(#metalDark)" stroke="#4c5660" strokeWidth="1.5" />
              <ellipse cx="250" cy="75" rx="20" ry="8" fill="url(#chromeGloss)" />

              {/* THE TARGET OCULAR LENS APERTURE (X: 250, Y: 72) */}
              {/* Outer Eyepiece Rubber Knurl */}
              <ellipse cx="250" cy="70" rx="24" ry="10" fill="#14181c" stroke="#4c5660" strokeWidth="1.5" />
              <ellipse cx="250" cy="70" rx="20" ry="8" fill="#080b0e" stroke="url(#brassAccent)" strokeWidth="1" />
              
              {/* Glowing High-Index Glass Optical Lens */}
              <ellipse cx="250" cy="70" rx="16" ry="6.5" fill="url(#lensGlass)" />
              <ellipse cx="248" cy="69" rx="8" ry="2.5" fill="white" opacity="0.6" filter="url(#glassBlur)" />

              {/* Reticle Crosshair etched onto Ocular Glass */}
              <line x1="242" y1="70" x2="258" y2="70" stroke="rgba(255,255,255,0.7)" strokeWidth="0.5" />
              <line x1="250" y1="66" x2="250" y2="74" stroke="rgba(255,255,255,0.7)" strokeWidth="0.5" />
              <circle cx="250" cy="70" r="3" stroke="#f45d12" strokeWidth="0.5" fill="none" />
            </svg>
          </motion.div>

        </div>

        {/* 3. LENS PASS-THROUGH GLOW PORTAL EFFECT */}
        <div className="absolute inset-0 flex items-center justify-center pointer-events-none z-30 overflow-hidden">
          <motion.div
            style={{
              opacity: lensGlowOpacity,
              scale: lensPortalScale,
            }}
            className="size-[500px] sm:size-[750px] rounded-full bg-radial-[circle_at_center,_var(--tw-gradient-stops)] from-[#48c6ef]/40 via-[#f45d12]/30 to-transparent blur-[50px]"
          />
          <motion.div
            style={{ opacity: lensGlowOpacity }}
            className="absolute size-[320px] rounded-full border border-dashed border-[#f45d12]/80 animate-spin"
            style-animation-duration="12s"
          />
        </div>

        {/* 4. DIVE TELEMETRY OVERLAY (Shown mid-scroll as camera zooms into eyepiece) */}
        <motion.div
          style={{ opacity: zoomStageTextOpacity }}
          className="absolute inset-0 flex flex-col items-center justify-center pointer-events-none z-35 text-center px-4"
        >
          <div className="rounded-full border border-[#f45d12]/40 bg-black/80 px-4 py-1.5 backdrop-blur-xl mb-3">
            <span className="text-xs font-mono font-bold text-[#f45d12] tracking-widest uppercase">
              ENTERING OCULAR APERTURE · MAGNIFICATION 5000X
            </span>
          </div>
          <h3 className="text-2xl sm:text-4xl font-black text-[#e1e0cc] tracking-tight">
            Focusing into the University Semantic Graph...
          </h3>
        </motion.div>

        {/* 5. INTRO STAGE UI: Headings, Badge, Tagline, and "Scroll to Dive" prompt */}
        <motion.div
          style={{ opacity: introUiOpacity, y: introUiY }}
          className="relative z-30 flex flex-col items-center text-center px-4 max-w-4xl mx-auto my-auto pointer-events-auto"
        >
          {/* Eyebrow Launch Pill */}
          <div className="inline-flex items-center gap-2 rounded-full border border-[#f45d12]/30 bg-[#f45d12]/10 px-4 py-1.5 text-xs font-mono text-[#f45d12] shadow-lg backdrop-blur-md mb-4">
            <Scan className="size-3.5 animate-spin" style={{ animationDuration: "10s" }} />
            <span>THWS RESEARCH · HIGH-RESOLUTION MICROSCOPY</span>
          </div>

          {/* Main Headline */}
          <h1 className="text-4xl sm:text-6xl lg:text-7xl font-black tracking-[-0.05em] text-[#e1e0cc] leading-[1.05]">
            Inspect University Data Under the{" "}
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-[#f45d12] via-amber-400 to-[#e1e0cc]">
              GEO Microscope.
            </span>
          </h1>

          <p className="mt-4 max-w-2xl text-sm sm:text-base lg:text-lg text-white/70 leading-relaxed font-normal">
            {isDe
              ? "Scrollen Sie nach unten, um direkt durch das Mikroskop-Okular in die semantische Datenwelt einzutauchen – oder öffnen Sie die Plattform direkt."
              : "Scroll down to plunge straight through the ocular eyepiece into the microscopic semantic data world – or enter the platform directly."}
          </p>

          {/* CTA Buttons */}
          <div className="mt-7 flex items-center gap-3.5 flex-wrap justify-center">
            <button
              type="button"
              onClick={scrollToDive}
              className="group inline-flex items-center gap-2.5 rounded-full bg-[#f45d12] hover:bg-[#e0520d] py-2.5 px-6 text-sm font-bold text-white shadow-xl shadow-[#f45d12]/30 transition-all hover:scale-105 cursor-pointer"
            >
              <span>{isDe ? "Durchs Okular eintauchen" : "Dive Into Ocular Lens"}</span>
              <ArrowDown className="size-4 group-hover:translate-y-1 transition-transform" />
            </button>

            <Link
              href={`/${locale}/auth/login`}
              className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/5 hover:bg-white/10 py-2.5 px-5 text-sm font-semibold text-[#e1e0cc] backdrop-blur-md transition-colors"
            >
              <LogIn className="size-4 text-[#f45d12]" />
              <span>{isDe ? "Zur Plattform" : "Enter Platform"}</span>
            </Link>
          </div>
        </motion.div>

        {/* 6. BOTTOM SCROLL INDICATOR */}
        <motion.div
          style={{ opacity: introUiOpacity }}
          className="relative z-30 flex flex-col items-center justify-center pb-2 text-white/50 text-xs font-mono pointer-events-none"
        >
          <span className="text-[11px] tracking-widest uppercase mb-1">
            {isDe ? "Nach unten scrollen zum Eintauchen" : "Scroll to Dive Through Lens"}
          </span>
          <ChevronDown className="size-4 animate-bounce text-[#f45d12]" />
        </motion.div>

        {/* 7. WORLD REVEAL: Semantic Data World revealed as you exit the eyepiece */}
        <motion.div
          style={{
            opacity: worldRevealOpacity,
            scale: worldRevealScale,
          }}
          className="absolute inset-0 pointer-events-none z-38 flex flex-col items-center justify-center text-center p-6 bg-radial-[circle_at_center,_var(--tw-gradient-stops)] from-[#070a0e] via-[#050709] to-black"
        >
          <div className="max-w-2xl space-y-4">
            <div className="inline-flex items-center gap-2 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3.5 py-1 text-xs font-mono text-emerald-400">
              <Sparkles className="size-3.5" />
              <span>{isDe ? "OKULAR-PASSAGE ERFOLGREICH" : "OCULAR PASSAGE COMPLETE"}</span>
            </div>
            <h2 className="text-3xl sm:text-5xl font-black text-[#e1e0cc] tracking-tight">
              {isDe ? "Willkommen im GEOlyse Datenraum." : "Welcome Inside the Semantic Lattice."}
            </h2>
            <p className="text-sm sm:text-base text-white/70">
              {isDe
                ? "Sie befinden sich nun in der semantischen Wissensebene. Erkunden Sie die interaktive Linse und Diagnosewerkzeuge unten."
                : "You are now inside the generative knowledge space. Explore the interactive lens scanner and architectural diagnostics below."}
            </p>
          </div>
        </motion.div>

      </div>

    </div>
  );
}
