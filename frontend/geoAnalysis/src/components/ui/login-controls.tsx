"use client";

import { useEffect, useState, useTransition } from "react";
import { Moon, Sun } from "lucide-react";
import { useRouter } from "next/navigation";
import { useTheme } from "next-themes";
import { cn } from "@/lib/utils";

export function LoginControls({
  locale,
  dict,
}: {
  locale: string;
  dict: Record<string, string>;
}) {
  const router = useRouter();
  const { resolvedTheme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);
  const [activeLocale, setActiveLocale] = useState(locale);
  const [, startTransition] = useTransition();

  useEffect(() => {
    setMounted(true);
    setActiveLocale(locale);
  }, [locale]);

  useEffect(() => {
    const alternateLocale = locale === "de" ? "en" : "de";
    router.prefetch(`/${alternateLocale}/auth/login`);
  }, [locale, router]);

  function switchLocale(nextLocale: "de" | "en") {
    if (nextLocale === activeLocale) return;

    setActiveLocale(nextLocale);
    startTransition(() => {
      router.replace(`/${nextLocale}/auth/login`, { scroll: false });
    });
  }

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

  return (
    <div className="inline-flex items-center gap-1 rounded-xl border border-slate-200 bg-white/95 p-1 shadow-sm backdrop-blur dark:border-white/10 dark:bg-[#20272e]/95">
      <button
        type="button"
        onClick={handleToggleTheme}
        className="flex size-8 items-center justify-center rounded-lg text-slate-600 transition-colors hover:bg-slate-100 hover:text-slate-950 dark:text-slate-300 dark:hover:bg-white/10 dark:hover:text-white"
        aria-label={isDark ? dict.theme_light : dict.theme_dark}
        title={isDark ? dict.theme_light : dict.theme_dark}
        suppressHydrationWarning
      >
        {isDark ? <Sun className="size-4" aria-hidden="true" /> : <Moon className="size-4" aria-hidden="true" />}
      </button>

      <span className="h-5 w-px bg-slate-200 dark:bg-white/10" aria-hidden="true" />

      <div className="relative inline-grid grid-cols-2 rounded-lg bg-slate-100 p-0.5 dark:bg-black/20">
        <span
          className={cn(
            "pointer-events-none absolute inset-y-0.5 left-0.5 w-[calc(50%-2px)] rounded-md bg-slate-950 shadow-sm transition-transform duration-300 ease-out dark:bg-white",
            activeLocale === "en" && "translate-x-full",
          )}
          aria-hidden="true"
        />
        {(["de", "en"] as const).map((language) => {
          const active = activeLocale === language;
          return (
            <button
              key={language}
              type="button"
              onMouseEnter={() => router.prefetch(`/${language}/auth/login`)}
              onFocus={() => router.prefetch(`/${language}/auth/login`)}
              onClick={() => switchLocale(language)}
              className={cn(
                "relative z-10 rounded-md px-2.5 py-1 text-[11px] font-semibold tracking-wide transition-colors",
                active
                  ? "text-white dark:text-slate-950"
                  : "text-slate-500 hover:text-slate-950 dark:text-slate-400 dark:hover:text-white",
              )}
              aria-pressed={active}
            >
              {language.toUpperCase()}
            </button>
          );
        })}
      </div>
    </div>
  );
}
