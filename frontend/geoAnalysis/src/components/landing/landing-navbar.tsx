"use client";

import { useState, useEffect, useTransition } from "react";
import Link from "next/link";
import { useRouter, usePathname } from "next/navigation";
import { useTheme } from "next-themes";
import { Moon, Sun, LogIn } from "lucide-react";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
  { id: "features", titleDe: "Funktionen", titleEn: "Features", widthClass: "w-[80px] lg:w-[88px]" },
  { id: "what-is-geo", titleDe: "GEO-Paradigma", titleEn: "GEO Paradigm", widthClass: "w-[108px] lg:w-[116px]" },
  { id: "geobot", titleDe: "GEObot KI", titleEn: "GEObot AI", widthClass: "w-[84px] lg:w-[92px]" },
  { id: "dashboard", titleDe: "Dashboard", titleEn: "Dashboard", widthClass: "w-[82px] lg:w-[90px]" },
  { id: "workflow", titleDe: "Ablauf", titleEn: "Workflow", widthClass: "w-[66px] lg:w-[74px]" },
  { id: "contact", titleDe: "THWS-Forschung", titleEn: "THWS Research", widthClass: "w-[112px] lg:w-[122px]" },
];

export function LandingNavbar({
  locale,
  isDe,
}: {
  locale: string;
  isDe: boolean;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const [mounted, setMounted] = useState(false);
  const [activeLocale, setActiveLocale] = useState<"de" | "en">(isDe ? "de" : "en");
  const [, startTransition] = useTransition();
  const { setTheme, resolvedTheme } = useTheme();

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    setActiveLocale(isDe ? "de" : "en");
  }, [isDe]);

  const currentIsDe = activeLocale === "de";
  const isDark = mounted && resolvedTheme === "dark";
  const isLanding = pathname === `/${locale}` || pathname === `/${locale}/` || pathname === "/";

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
    const targetPath = pathname
      ? pathname.replace(/^\/(de|en)/, `/${nextLocale}`)
      : `/${nextLocale}`;
    startTransition(() => {
      router.replace(targetPath, { scroll: false });
    });
  };

  const [activeSection, setActiveSection] = useState<string | null>(null);

  // Scroll-spy to detect active section on the landing page
  useEffect(() => {
    if (!isLanding) {
      setActiveSection(null);
      return;
    }

    const handleScroll = () => {
      const scrollY = window.scrollY;
      const offset = 220; // threshold under the fixed navbar

      for (let i = NAV_ITEMS.length - 1; i >= 0; i--) {
        const item = NAV_ITEMS[i];
        const el = document.getElementById(item.id);
        if (el) {
          const top = el.offsetTop - offset;
          const bottom = top + el.offsetHeight;
          if (scrollY >= top && scrollY < bottom) {
            setActiveSection(item.id);
            return;
          }
        }
      }

      // If at the very top of the page, no section or first section if scrolled a bit
      if (scrollY < 400) {
        setActiveSection(null);
      }
    };

    window.addEventListener("scroll", handleScroll, { passive: true });
    handleScroll();
    return () => window.removeEventListener("scroll", handleScroll);
  }, [isLanding, pathname, locale]);

  const handleNavClick = (e: React.MouseEvent<HTMLAnchorElement>, id: string) => {
    if (isLanding) {
      e.preventDefault();
      setActiveSection(id);
      window.history.replaceState(null, "", `#${id}`);

      const target = document.getElementById(id);
      if (!target) return;

      // This deliberately uses an immediate browser scroll. The landing hero has
      // its own scroll-driven video transform; a second animated scroll can be
      // cancelled by that work on Safari/iOS and leave the page at the hero.
      const yCoordinate = target.getBoundingClientRect().top + window.scrollY - 112;
      window.scrollTo({ top: Math.max(0, yCoordinate), behavior: "auto" });
    }
  };

  return (
    <header className="fixed top-0 inset-x-0 z-50 flex justify-center pt-3 sm:pt-4 pointer-events-none px-4">
      <div className="inline-flex items-center gap-3 sm:gap-5 md:gap-6 rounded-full border border-slate-200/80 bg-white/90 text-slate-800 shadow-xl backdrop-blur-2xl pointer-events-auto transition-all hover:border-slate-300 dark:border-white/20 dark:bg-black/85 dark:text-[#e1e0cc] dark:shadow-2xl dark:hover:border-white/30 px-4 py-2 sm:px-6 sm:py-2.5">
        
        {/* Clean GEOlyse Branding */}
        <div className="flex items-center mr-1 sm:mr-2">
          <Link href={`/${locale}`} className="flex items-center leading-none tracking-[-0.06em]">
            <span className="font-geolyse-geo text-2xl sm:text-3xl font-bold tracking-[-0.08em] text-[#f45d12]">GEO</span>
            <span className="font-geolyse-lyse ml-0.5 text-2xl sm:text-3xl font-semibold tracking-[-0.09em] text-slate-900 dark:text-white">lyse</span>
          </Link>
        </div>

        {/* Navigation Anchor Links: Fixed Slots for Zero Jitter / Size Shifts */}
        <nav className="hidden md:flex items-center gap-1 sm:gap-1.5 text-xs sm:text-sm font-semibold">
          {NAV_ITEMS.map((item) => {
            const isActive = activeSection === item.id;
            return (
              <a
                key={item.id}
                href={isLanding ? `#${item.id}` : `/${activeLocale}#${item.id}`}
                onClick={(e) => handleNavClick(e, item.id)}
                className={cn(
                  "py-1.5 rounded-full transition-all text-xs sm:text-sm whitespace-nowrap text-center justify-center flex items-center shrink-0",
                  item.widthClass,
                  isActive
                    ? "bg-[#f45d12]/15 text-[#f45d12] font-bold border border-[#f45d12]/40 shadow-[0_0_0_3px_rgba(244,93,18,0.12),0_8px_20px_rgba(244,93,18,0.16)] dark:shadow-[0_0_0_3px_rgba(244,93,18,0.16),0_8px_22px_rgba(244,93,18,0.2)]"
                    : "text-slate-600 hover:text-slate-900 hover:bg-slate-100/80 dark:text-[#e1e0cc]/75 dark:hover:text-white dark:hover:bg-white/5",
                )}
              >
                {currentIsDe ? item.titleDe : item.titleEn}
              </a>
            );
          })}
        </nav>

        {/* Controls: Theme Toggle + Locale Switch + Sign In */}
        <div className="flex items-center gap-2.5 sm:gap-3.5 border-l border-slate-200 dark:border-white/20 pl-2.5 sm:pl-5 shrink-0">
          <button
            type="button"
            onClick={handleToggleTheme}
            className="flex size-9 items-center justify-center rounded-full text-slate-600 hover:text-slate-900 hover:bg-slate-100 dark:text-white/80 dark:hover:text-white dark:hover:bg-white/10 transition-colors cursor-pointer shrink-0"
            aria-label={currentIsDe ? "Design wechseln" : "Toggle Theme"}
          >
            {isDark ? <Sun className="size-4 sm:size-4.5" /> : <Moon className="size-4 sm:size-4.5" />}
          </button>

          <div className="flex items-center rounded-full bg-slate-100 dark:bg-white/10 p-0.5 text-xs font-mono shrink-0">
            {(["de", "en"] as const).map((lang) => (
              <button
                key={lang}
                type="button"
                onClick={() => switchLocale(lang)}
                className={cn(
                  "w-9 py-1 rounded-full transition-colors font-semibold cursor-pointer text-center",
                  activeLocale === lang
                    ? "bg-[#f45d12] text-white font-bold"
                    : "text-slate-500 hover:text-slate-900 dark:text-white/60 dark:hover:text-white",
                )}
              >
                {lang.toUpperCase()}
              </button>
            ))}
          </div>

          <Link
            href={`/${activeLocale}/auth/login`}
            className="ml-1 inline-flex items-center justify-center gap-2 rounded-full bg-slate-900 text-white hover:bg-[#f45d12] dark:bg-white dark:text-black dark:hover:bg-[#f45d12] dark:hover:text-white px-3 sm:w-[116px] py-2 sm:py-2.5 text-xs sm:text-sm font-bold transition-all shadow-md shrink-0"
          >
            <LogIn className="size-3.5 sm:size-4 shrink-0" />
            <span className="hidden sm:inline text-center">{currentIsDe ? "Anmelden" : "Sign In"}</span>
          </Link>
        </div>

      </div>
    </header>
  );
}
