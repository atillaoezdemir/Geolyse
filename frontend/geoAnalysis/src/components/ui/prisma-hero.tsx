"use client";

import { motion, useInView } from "framer-motion";
import { ArrowRight, LogIn, Moon, Sun, Scan, Sparkles } from "lucide-react";
import { useRef, useEffect, useState, useTransition } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useTheme } from "next-themes";
import { cn } from "@/lib/utils";

/* ---------------- WordsPullUp ---------------- */
interface WordsPullUpProps {
  text: string;
  className?: string;
  showAsterisk?: boolean;
  style?: React.CSSProperties;
}

export const WordsPullUp = ({ text, className = "", showAsterisk = false, style }: WordsPullUpProps) => {
  const ref = useRef<HTMLDivElement>(null);
  const isInView = useInView(ref, { once: true });
  const words = text.split(" ");

  return (
    <div ref={ref} className={`inline-flex flex-wrap items-baseline ${className}`} style={style}>
      {words.map((word, i) => {
        const isLast = i === words.length - 1;
        return (
          <motion.span
            key={i}
            initial={{ y: 35, opacity: 0 }}
            animate={isInView ? { y: 0, opacity: 1 } : {}}
            transition={{ duration: 0.7, delay: i * 0.08, ease: [0.16, 1, 0.3, 1] }}
            className="inline-flex items-baseline relative"
            style={{ marginRight: isLast ? 0 : "0.22em" }}
          >
            <span>{word}</span>
            {showAsterisk && isLast && (
              <span className="ml-1 text-[0.42em] font-extrabold text-[#f45d12] select-none -translate-y-4 sm:-translate-y-6 lg:-translate-y-8">
                *
              </span>
            )}
          </motion.span>
        );
      })}
    </div>
  );
};

/* ---------------- MicroscopeNeuralCanvas ---------------- */
function MicroscopeNeuralCanvas() {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    let animationFrameId: number;
    let width = (canvas.width = canvas.offsetWidth);
    let height = (canvas.height = canvas.offsetHeight);

    const handleResize = () => {
      if (!canvas) return;
      width = canvas.width = canvas.offsetWidth;
      height = canvas.height = canvas.offsetHeight;
    };

    window.addEventListener("resize", handleResize);

    // Particle nodes
    const nodeCount = Math.min(65, Math.floor((width * height) / 18000));
    const nodes = Array.from({ length: nodeCount }, () => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.45,
      vy: (Math.random() - 0.5) * 0.45,
      radius: Math.random() * 2 + 1.2,
      isPrimary: Math.random() > 0.75,
    }));

    let scanAngle = 0;

    const render = () => {
      ctx.clearRect(0, 0, width, height);

      const centerX = width / 2;
      const centerY = height * 0.42;

      // 1. Concentric Scientific Reticle Rings in Center
      ctx.save();
      ctx.strokeStyle = "rgba(255, 255, 255, 0.06)";
      ctx.lineWidth = 1;

      // Outer ring
      ctx.beginPath();
      ctx.arc(centerX, centerY, Math.min(width * 0.32, 280), 0, Math.PI * 2);
      ctx.stroke();

      // Dashed Middle ring
      ctx.setLineDash([4, 6]);
      ctx.strokeStyle = "rgba(244, 93, 18, 0.12)";
      ctx.beginPath();
      ctx.arc(centerX, centerY, Math.min(width * 0.22, 190), 0, Math.PI * 2);
      ctx.stroke();

      // Inner Optics ring
      ctx.setLineDash([]);
      ctx.strokeStyle = "rgba(255, 255, 255, 0.08)";
      ctx.beginPath();
      ctx.arc(centerX, centerY, Math.min(width * 0.12, 100), 0, Math.PI * 2);
      ctx.stroke();

      // Reticle Crosshairs
      ctx.strokeStyle = "rgba(255, 255, 255, 0.05)";
      ctx.beginPath();
      ctx.moveTo(centerX - 320, centerY);
      ctx.lineTo(centerX + 320, centerY);
      ctx.moveTo(centerX, centerY - 240);
      ctx.lineTo(centerX, centerY + 240);
      ctx.stroke();

      // 2. Microscope Radar Sweep
      scanAngle += 0.008;
      const scanRadius = Math.min(width * 0.38, 340);
      const sweepGrad = ctx.createRadialGradient(centerX, centerY, 0, centerX, centerY, scanRadius);
      sweepGrad.addColorStop(0, "rgba(244, 93, 18, 0.15)");
      sweepGrad.addColorStop(0.5, "rgba(244, 93, 18, 0.04)");
      sweepGrad.addColorStop(1, "transparent");

      ctx.fillStyle = sweepGrad;
      ctx.beginPath();
      ctx.moveTo(centerX, centerY);
      ctx.arc(centerX, centerY, scanRadius, scanAngle, scanAngle + Math.PI / 4);
      ctx.closePath();
      ctx.fill();
      ctx.restore();

      // 3. Connect Nodes with Neural Filaments
      for (let i = 0; i < nodes.length; i++) {
        for (let j = i + 1; j < nodes.length; j++) {
          const dx = nodes[i].x - nodes[j].x;
          const dy = nodes[i].y - nodes[j].y;
          const dist = Math.sqrt(dx * dx + dy * dy);

          if (dist < 120) {
            const alpha = (1 - dist / 120) * 0.22;
            ctx.strokeStyle = nodes[i].isPrimary || nodes[j].isPrimary
              ? `rgba(244, 93, 18, ${alpha * 1.5})`
              : `rgba(225, 224, 204, ${alpha})`;
            ctx.lineWidth = 0.85;
            ctx.beginPath();
            ctx.moveTo(nodes[i].x, nodes[i].y);
            ctx.lineTo(nodes[j].x, nodes[j].y);
            ctx.stroke();
          }
        }
      }

      // 4. Update & Draw Nodes
      nodes.forEach((node) => {
        node.x += node.vx;
        node.y += node.vy;

        if (node.x < 0 || node.x > width) node.vx *= -1;
        if (node.y < 0 || node.y > height) node.vy *= -1;

        ctx.beginPath();
        ctx.arc(node.x, node.y, node.radius, 0, Math.PI * 2);
        ctx.fillStyle = node.isPrimary
          ? "rgba(244, 93, 18, 0.85)"
          : "rgba(225, 224, 204, 0.65)";
        ctx.fill();

        if (node.isPrimary) {
          ctx.beginPath();
          ctx.arc(node.x, node.y, node.radius * 2.4, 0, Math.PI * 2);
          ctx.fillStyle = "rgba(244, 93, 18, 0.15)";
          ctx.fill();
        }
      });

      animationFrameId = requestAnimationFrame(render);
    };

    render();

    return () => {
      window.removeEventListener("resize", handleResize);
      cancelAnimationFrame(animationFrameId);
    };
  }, []);

  return <canvas ref={canvasRef} className="absolute inset-0 h-full w-full pointer-events-none" />;
}

/* ---------------- PrismaHero ---------------- */
interface PrismaHeroProps {
  locale?: string;
  brandTitle?: string;
  badgeText?: string;
  tagline?: string;
  ctaText?: string;
  ctaHref?: string;
  secondaryCtaText?: string;
  navItems?: { label: string; href: string }[];
}

export const PrismaHero = ({
  locale = "en",
  brandTitle = "GEOlyse",
  badgeText = "THWS Academic Research Lab · Generative Engine Optimization",
  tagline = "Engineering the future of university discovery. We transform academic website architectures into high-density knowledge graphs so AI search engines cite degree programs with supreme authority.",
  ctaText = "Enter Platform",
  ctaHref,
  secondaryCtaText = "Inspect Science",
  navItems,
}: PrismaHeroProps) => {
  const router = useRouter();
  const { resolvedTheme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);
  const [activeLocale, setActiveLocale] = useState(locale);
  const [, startTransition] = useTransition();
  const isDe = activeLocale === "de";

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

  const resolvedNavItems = navItems || [
    { label: locale === "de" ? "GEO Paradigma" : "GEO Science", href: "#what-is-geo" },
    { label: locale === "de" ? "Mikroskop Linse" : "Microscope Lens", href: "#lab" },
    { label: locale === "de" ? "Architektur" : "Architecture", href: "#features" },
    { label: locale === "de" ? "THWS Kontakt" : "THWS Research", href: "#contact" },
  ];

  const targetLoginHref = ctaHref || `/${locale}/auth/login`;

  return (
    <section className="h-screen min-h-[700px] w-full p-2 sm:p-4 lg:p-6 bg-[#080a0d]">
      <div className="relative h-full w-full overflow-hidden rounded-2xl md:rounded-[2.5rem] border border-white/15 shadow-2xl bg-[#06080a] flex flex-col justify-between">
        
        {/* Dynamic Generative Neural Canvas (Zero CDN dependency, zero 403s) */}
        <MicroscopeNeuralCanvas />

        {/* Ambient Dark Gradients & Radial Vignette */}
        <div className="pointer-events-none absolute inset-0 bg-radial-[ellipse_at_center,_var(--tw-gradient-stops)] from-transparent via-black/40 to-black/90" />
        <div className="pointer-events-none absolute inset-0 bg-gradient-to-t from-black via-transparent to-black/70" />

        {/* Fine Noise Texture Overlay */}
        <div
          className="pointer-events-none absolute inset-0 opacity-25 mix-blend-overlay"
          style={{
            backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noiseFilter'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noiseFilter)' opacity='0.08'/%3E%3C/svg%3E")`,
          }}
        />

        {/* 1. TOP STAGE: Floating Pill Navbar */}
        <header className="relative z-30 pt-4 sm:pt-6 px-4 flex justify-center">
          <div className="inline-flex items-center gap-3 sm:gap-6 md:gap-8 rounded-full border border-white/15 bg-black/75 px-4 py-2 sm:px-6 sm:py-2.5 shadow-2xl backdrop-blur-2xl">
            
            {/* Live Indicator + Logo */}
            <div className="flex items-center gap-2 mr-1">
              <span className="relative flex size-2.5">
                <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-[#f45d12] opacity-75" />
                <span className="relative inline-flex size-2.5 rounded-full bg-[#f45d12]" />
              </span>
              <span className="text-[12px] font-bold tracking-widest text-[#e1e0cc] uppercase font-mono">
                GEOlyse
              </span>
            </div>

            {/* Anchor Links */}
            <nav className="hidden md:flex items-center gap-6">
              {resolvedNavItems.map((item) => (
                <a
                  key={item.label}
                  href={item.href}
                  className="text-xs font-medium text-[#e1e0cc]/75 hover:text-[#e1e0cc] transition-colors"
                >
                  {item.label}
                </a>
              ))}
            </nav>

            {/* Controls: Theme + Locale + Login */}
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
                href={targetLoginHref}
                className="ml-1 inline-flex items-center gap-1.5 rounded-full bg-white text-black hover:bg-[#f45d12] hover:text-white px-3.5 py-1 text-xs font-bold transition-all shadow-md"
              >
                <LogIn className="size-3.5" />
                <span className="hidden sm:inline">{isDe ? "Anmelden" : "Sign In"}</span>
              </Link>
            </div>

          </div>
        </header>

        {/* 2. CENTER STAGE: Telemetry Coordinate Watermark */}
        <div className="relative z-20 flex flex-col items-center justify-center pointer-events-none px-4">
          <div className="inline-flex items-center gap-2 rounded-full border border-white/10 bg-black/40 px-3.5 py-1 text-[11px] font-mono text-white/50 backdrop-blur-md">
            <span className="size-1.5 rounded-full bg-emerald-400 animate-pulse" />
            <span>MICROSCOPE SCANNER · ACTIVE HUD</span>
            <span className="text-white/20">|</span>
            <span className="text-white/70">COORDS: 49.7913° N, 9.9534° E</span>
          </div>
        </div>

        {/* 3. BOTTOM STAGE: Two-Tier Layout (No Text Collisions) */}
        <div className="relative z-20 px-5 pb-3 sm:px-8 sm:pb-5 md:px-12 md:pb-6">
          
          {/* Upper Tier: Badges + Description + Action Buttons */}
          <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-5 sm:gap-6 mb-3 sm:mb-5">
            
            <div className="max-w-2xl space-y-2.5">
              <div className="inline-flex items-center gap-2 rounded-full border border-white/15 bg-black/50 px-3 py-1 text-[11px] font-mono text-[#f45d12] backdrop-blur-md">
                <Scan className="size-3 text-[#f45d12] animate-pulse" />
                <span>{badgeText}</span>
              </div>

              <p className="text-xs sm:text-sm md:text-base text-[#e1e0cc]/80 leading-relaxed font-normal">
                {tagline}
              </p>
            </div>

            {/* Action Buttons */}
            <div className="flex items-center gap-3 shrink-0 flex-wrap">
              <Link
                href={targetLoginHref}
                className="group inline-flex items-center gap-3 rounded-full bg-[#f45d12] hover:bg-[#e0520d] py-1.5 pl-6 pr-2 text-sm sm:text-base font-bold text-white shadow-2xl shadow-[#f45d12]/40 transition-all hover:gap-4"
              >
                <span>{ctaText}</span>
                <span className="flex size-9 sm:size-10 items-center justify-center rounded-full bg-black text-white transition-transform group-hover:scale-110">
                  <ArrowRight className="size-4" />
                </span>
              </Link>

              <a
                href="#lab"
                className="inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/5 px-4 py-2 text-xs sm:text-sm font-semibold text-[#e1e0cc] backdrop-blur-md transition-colors hover:bg-white/10"
              >
                <Sparkles className="size-3.5 text-[#f45d12]" />
                <span>{secondaryCtaText}</span>
              </a>
            </div>

          </div>

          {/* Lower Tier: Monumental Typographic Bedrock Title (Full-Width, Clamped) */}
          <div className="w-full overflow-hidden border-t border-white/10 pt-1 sm:pt-2">
            <h1 className="w-full font-black leading-[0.78] tracking-[-0.075em] text-[clamp(3.8rem,14vw,14rem)] text-[#e1e0cc] select-none text-left drop-shadow-2xl">
              <WordsPullUp text={brandTitle} showAsterisk />
            </h1>
          </div>

        </div>

      </div>
    </section>
  );
};
