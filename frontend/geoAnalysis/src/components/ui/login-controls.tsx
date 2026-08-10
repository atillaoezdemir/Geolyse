"use client";

import React, { useEffect, useState } from "react";
import { Moon, Sun, ChevronDown } from "lucide-react";
import { useTheme } from "next-themes";
import { useRouter, usePathname } from "next/navigation";
import { cn } from "@/lib/utils";

export function LoginControls({ locale, dict }: { locale: string; dict: any }) {
  const { theme, setTheme } = useTheme();
  const [mounted, setMounted] = useState(false);
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    setMounted(true);
  }, []);

  const languages = [
    { code: "tr", flag: "🇹🇷", label: "Türkçe" },
    { code: "en", flag: "🇺🇸", label: "English" },
    { code: "de", flag: "🇩🇪", label: "Deutsch" },
  ];

  const currentLang = languages.find(l => l.code === locale) || languages[0];

  if (!mounted) return null;

  return (
    <div className="flex items-center gap-3 bg-card/40 backdrop-blur-xl p-2 rounded-2xl border border-white/10 shadow-2xl animate-in slide-in-from-top-4 duration-1000">
      {/* Theme Toggle */}
      <button
        onClick={() => setTheme(theme === "dark" ? "light" : "dark")}
        className="size-10 flex items-center justify-center rounded-xl bg-background/50 text-foreground hover:bg-primary/20 hover:text-primary transition-all duration-300"
        title={mounted ? (theme === "dark" ? dict.light_mode : dict.dark_mode) : dict.light_mode}
      >
        {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
      </button>

      {/* Vertical Divider */}
      <div className="w-px h-6 bg-white/10" />

      {/* Language Dropdown */}
      <div className="relative group/lang">
        <button className="h-10 px-3 flex items-center gap-2 rounded-xl bg-background/50 text-foreground hover:bg-white/10 transition-all duration-300">
          <span className="text-xl">{currentLang.flag}</span>
          <span className="text-xs font-black uppercase tracking-widest">{currentLang.code}</span>
          <ChevronDown size={14} className="opacity-50 group-hover/lang:rotate-180 transition-transform duration-300" />
        </button>

        {/* Dropdown Menu */}
        <div className="absolute top-full right-0 mt-2 min-w-[140px] bg-card/90 backdrop-blur-2xl border border-white/10 rounded-2xl shadow-2xl overflow-hidden opacity-0 invisible group-hover/lang:opacity-100 group-hover/lang:visible translate-y-2 group-hover/lang:translate-y-0 transition-all duration-300 z-50">
          {languages.map((lang) => (
            <button
              key={lang.code}
              onClick={() => {
                const newPath = pathname.replace(`/${locale}`, `/${lang.code}`);
                router.push(newPath);
              }}
              className={cn(
                "w-full flex items-center gap-3 p-3 text-left transition-all duration-300",
                locale === lang.code 
                  ? "bg-primary/10 text-primary" 
                  : "hover:bg-white/5 text-muted-foreground hover:text-foreground"
              )}
            >
              <span className="text-xl">{lang.flag}</span>
              <div className="flex flex-col">
                <span className="text-[10px] font-black uppercase tracking-tighter leading-none">{lang.code}</span>
                <span className="text-[11px] font-bold opacity-70 mt-0.5">{lang.label}</span>
              </div>
              {locale === lang.code && <div className="ml-auto size-1.5 rounded-full bg-primary shadow-[0_0_8px_rgba(61,154,139,0.5)]" />}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
