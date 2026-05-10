"use client";

import Link from "next/link";
import { Menu, MoveRight, X } from "lucide-react";
import * as React from "react";

import { cn } from "@/lib/utils";

type NavItem = {
  label: string;
  href: string;
};

interface EditorialNavbarProps {
  brand?: string;
  items: NavItem[];
  ctaLabel: string;
  ctaHref: string;
  activeHref?: string;
}

export function EditorialNavbar({
  brand = "Wuerzburg Journal Platform",
  items,
  ctaLabel,
  ctaHref,
  activeHref,
}: EditorialNavbarProps) {
  const [isOpen, setIsOpen] = React.useState(false);

  React.useEffect(() => {
    const closeMenu = () => setIsOpen(false);
    window.addEventListener("resize", closeMenu);
    return () => window.removeEventListener("resize", closeMenu);
  }, []);

  return (
    <header className="sticky top-0 z-50 px-3 pt-3 md:px-6 md:pt-5">
      <div className="mx-auto max-w-7xl">
        <nav
          aria-label="Main navigation"
          className="relative rounded-[1.75rem] border border-[#e6d7c2]/85 bg-[#fbf4ea]/88 px-4 py-3 shadow-[0_18px_60px_-32px_rgba(47,30,17,0.25)] backdrop-blur-xl md:px-6"
        >
          <div className="flex items-center justify-between gap-4">
            <Link
              href="/"
              className="group flex min-w-0 items-center gap-3 rounded-2xl px-1 py-1 outline-none transition focus-visible:ring-2 focus-visible:ring-[#9c6b37]/35"
            >
              <div className="grid h-11 w-11 shrink-0 place-items-center rounded-full border border-[#3e2d20]/10 bg-[#22170f] text-[#f7efe4] shadow-[0_16px_30px_-18px_rgba(0,0,0,0.8)] transition-transform duration-300 group-hover:scale-[1.04]">
                <span className="text-xs font-semibold tracking-[0.22em]">W</span>
              </div>
              <div className="min-w-0">
                <p className="truncate text-[11px] uppercase tracking-[0.38em] text-[#9c6b37]">
                  Wuerzburg
                </p>
                <p className="truncate font-serif text-lg leading-none text-[#241912]">
                  {brand}
                </p>
              </div>
            </Link>

            <div className="hidden items-center gap-2 rounded-full border border-[#eadcc8] bg-white/70 p-1.5 md:flex">
              {items.map((item) => {
                const isActive = activeHref === item.href;
                return (
                  <Link
                    key={item.label}
                    href={item.href}
                    aria-current={isActive ? "page" : undefined}
                    className={cn(
                      "group relative rounded-full px-4 py-2.5 text-sm font-medium text-[#5d4737] outline-none transition-all duration-300 focus-visible:ring-2 focus-visible:ring-[#9c6b37]/35",
                      "hover:bg-[#f1e4d3] hover:text-[#20150f]",
                      isActive && "bg-[#22170f] text-[#f8f0e5] shadow-[0_14px_30px_-18px_rgba(0,0,0,0.65)]",
                    )}
                  >
                    <span className="relative z-10">{item.label}</span>
                    {!isActive ? (
                      <span className="absolute inset-x-4 bottom-1 h-px origin-left scale-x-0 bg-[#9c6b37] transition-transform duration-300 group-hover:scale-x-100" />
                    ) : null}
                  </Link>
                );
              })}
            </div>

            <div className="hidden md:block">
              <Link
                href={ctaHref}
                className="group inline-flex items-center gap-2 rounded-full border border-[#2f2117] bg-[#22170f] px-5 py-3 text-sm font-medium text-[#f8efe2] shadow-[0_18px_30px_-18px_rgba(0,0,0,0.8)] outline-none transition-all duration-300 hover:-translate-y-0.5 hover:bg-[#3a281c] focus-visible:ring-2 focus-visible:ring-[#9c6b37]/35"
              >
                {ctaLabel}
                <MoveRight className="h-4 w-4 transition-transform duration-300 group-hover:translate-x-0.5" />
              </Link>
            </div>

            <button
              type="button"
              aria-expanded={isOpen}
              aria-controls="mobile-nav-panel"
              aria-label={isOpen ? "Close navigation" : "Open navigation"}
              onClick={() => setIsOpen((open) => !open)}
              className="inline-flex h-11 w-11 items-center justify-center rounded-full border border-[#e5d6c3] bg-white/75 text-[#241912] outline-none transition hover:bg-[#f1e4d3] focus-visible:ring-2 focus-visible:ring-[#9c6b37]/35 md:hidden"
            >
              {isOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
          </div>

          <div
            id="mobile-nav-panel"
            className={cn(
              "overflow-hidden transition-all duration-300 md:hidden",
              isOpen ? "max-h-[420px] pt-4 opacity-100" : "max-h-0 opacity-0",
            )}
          >
            <div className="rounded-[1.5rem] border border-[#eadbc7] bg-white/82 p-3 shadow-[0_22px_40px_-28px_rgba(47,30,17,0.35)] backdrop-blur-xl">
              <div className="grid gap-2">
                {items.map((item) => {
                  const isActive = activeHref === item.href;
                  return (
                    <Link
                      key={item.label}
                      href={item.href}
                      aria-current={isActive ? "page" : undefined}
                      onClick={() => setIsOpen(false)}
                      className={cn(
                        "rounded-2xl px-4 py-3 text-sm font-medium text-[#5d4737] outline-none transition-all duration-300 focus-visible:ring-2 focus-visible:ring-[#9c6b37]/35",
                        "hover:bg-[#f5eadc] hover:text-[#20150f]",
                        isActive && "bg-[#22170f] text-[#f8f0e5]",
                      )}
                    >
                      {item.label}
                    </Link>
                  );
                })}
              </div>

              <Link
                href={ctaHref}
                onClick={() => setIsOpen(false)}
                className="mt-3 inline-flex w-full items-center justify-center gap-2 rounded-2xl border border-[#2f2117] bg-[#22170f] px-5 py-3 text-sm font-medium text-[#f8efe2] shadow-[0_18px_30px_-18px_rgba(0,0,0,0.8)] outline-none transition-all duration-300 hover:bg-[#3a281c] focus-visible:ring-2 focus-visible:ring-[#9c6b37]/35"
              >
                {ctaLabel}
                <MoveRight className="h-4 w-4" />
              </Link>
            </div>
          </div>
        </nav>
      </div>
    </header>
  );
}
