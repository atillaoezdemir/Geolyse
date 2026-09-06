import Link from "next/link";
import { ArrowRight, MousePointer2, SlidersHorizontal } from "lucide-react";
import { Button } from "@/components/ui/button";
import { LandingDashboardCustomizerDemo } from "./landing-dashboard-customizer-demo";

interface DashboardCustomizerSectionProps {
  locale: string;
  isDe: boolean;
}

export function DashboardCustomizerSection({ locale, isDe }: DashboardCustomizerSectionProps) {
  return (
    <section
      id="dashboard"
      className="relative scroll-mt-28 overflow-hidden border-t border-slate-200/80 bg-[#f8fafc] py-20 text-slate-900 transition-colors dark:border-white/10 dark:bg-[#050709] dark:text-[#e1e0cc] sm:py-28"
    >
      <div className="pointer-events-none absolute -right-36 top-10 size-[32rem] rounded-full bg-[#f45d12]/10 blur-[140px] dark:bg-[#f45d12]/15" />
      <div className="container relative z-10 mx-auto max-w-7xl px-3 sm:px-6 lg:px-8">
        <div className="mx-auto mb-10 max-w-3xl text-center">
          <div className="mb-3 inline-flex items-center gap-2 rounded-full border border-[#f45d12]/30 bg-[#f45d12]/10 px-4 py-1.5 text-xs font-bold text-[#f45d12] shadow-xs">
            <SlidersHorizontal className="size-4" />
            <span>{isDe ? "Live Dashboard-Playground" : "Live Dashboard Playground"}</span>
          </div>
          <h2 className="text-3xl font-extrabold tracking-tight sm:text-4xl">
            {isDe ? "Dashboard anpassen: Direkt im echten Layout" : "Customize your dashboard in the real layout"}
          </h2>
          <p className="mt-3 text-base leading-relaxed text-slate-600 dark:text-white/70">
            {isDe
              ? "Verschieben, vergrößern oder verkleinern Sie die echten Workspace-Widgets. Die Demo verwendet dieselben Grid- und Resize-Interaktionen wie GEOlyse."
              : "Move, expand, or reduce real workspace widgets. This demo uses the same grid and resize interactions as GEOlyse."}
          </p>
        </div>

        <div className="rounded-3xl border border-slate-300/90 bg-white/95 p-3 shadow-2xl ring-1 ring-slate-900/5 transition-colors dark:border-white/15 dark:bg-[#070b10] dark:ring-white/10 sm:p-5 lg:p-7">
          <div className="mb-3 flex items-center gap-2 rounded-xl border border-amber-500/30 bg-amber-500/10 px-3.5 py-3 text-xs font-medium text-amber-800 dark:text-amber-300">
            <MousePointer2 className="size-4 shrink-0 text-[#f45d12]" />
            <span>
              {isDe
                ? "Fahren Sie über ein Widget: Ziehen zum Verschieben, die Kanten zum Skalieren. Änderungen werden in dieser Demo automatisch gespeichert."
                : "Hover a widget: drag to move it and use its edges to resize it. Changes are saved automatically for this demo."}
            </span>
          </div>
          <LandingDashboardCustomizerDemo locale={locale} isDe={isDe} variant="embedded" />
        </div>

        <div className="mt-10 text-center">
          <Button
            asChild
            size="lg"
            className="gap-2.5 rounded-full bg-[#f45d12] px-8 py-3.5 font-bold text-white shadow-xl shadow-[#f45d12]/30 transition-all hover:scale-105 hover:bg-[#e0520d]"
          >
            <Link href={`/${locale}/auth/login`}>
              <span>{isDe ? "Eigenes Dashboard im Workspace anpassen" : "Customize your dashboard in the workspace"}</span>
              <ArrowRight className="size-4" />
            </Link>
          </Button>
        </div>
      </div>
    </section>
  );
}
