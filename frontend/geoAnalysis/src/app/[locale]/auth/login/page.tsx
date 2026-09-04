import Image from "next/image";
import { ThwsCampusIllustration } from "@/components/ui/thws-campus-illustration";
import { LoginControls } from "@/components/ui/login-controls";
import { LoginForm } from "@/components/ui/login-form";
import { getDictionary } from "@/lib/get-dictionary";

export default async function LoginPage({ params }: { params: Promise<{ locale: string }> }) {
  const { locale } = await params;
  const dict = await getDictionary(locale);

  return (
    <main className="h-[100svh] overflow-hidden bg-[#f5f5f2] p-3 text-slate-950 transition-colors dark:bg-[#0f1317] dark:text-slate-50 sm:p-5 lg:p-6">
      <div className="grid h-full min-h-0 grid-rows-[minmax(0,0.37fr)_minmax(0,0.63fr)] overflow-hidden rounded-[1.5rem] border border-slate-200 bg-white shadow-[0_24px_80px_rgba(15,23,42,0.10)] transition-colors dark:border-white/10 dark:bg-[#171c21] dark:shadow-[0_24px_80px_rgba(0,0,0,0.30)] lg:grid-cols-[minmax(23rem,0.93fr)_minmax(34rem,1.07fr)] lg:grid-rows-1">
        <section className="relative isolate flex min-h-0 overflow-hidden bg-[#f45d12] px-6 py-5 text-white transition-colors dark:bg-[#642108] sm:px-9 sm:py-7 lg:px-12 lg:py-11">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_8%_8%,rgba(255,255,255,0.26),transparent_28%),linear-gradient(145deg,#f7671f_0%,#f45d12_55%,#c9440d_100%)] dark:bg-[radial-gradient(circle_at_12%_4%,rgba(255,177,117,0.24),transparent_28%),linear-gradient(145deg,#8b2f0b_0%,#642108_58%,#2b1711_100%)]" />
          <div className="absolute -left-16 top-1/4 size-64 rounded-full border-[20px] border-white/10 dark:border-white/5" />
          <div className="absolute -right-24 -top-28 size-[28rem] rounded-full border-[34px] border-black/10 dark:border-black/25" />
          <div className="relative z-10 flex h-full min-h-0 w-full flex-col justify-between">
            {/* Top: THWS Logo and University Name */}
            <div className="flex shrink-0 items-center gap-3">
              <div className="flex size-10 items-center justify-center rounded-xl bg-white p-1.5 shadow-sm">
                <Image src="/brand/thws-logo.png" alt="THWS" width={42} height={22} className="h-auto w-full object-contain" priority />
              </div>
              <div className="border-l border-white/35 pl-3 text-[11px] font-medium leading-snug text-white/90 sm:text-xs">
                <p>{dict.auth.institution_name}</p>
                <p>{dict.auth.institution_location}</p>
              </div>
            </div>

            {/* Unified Center Stage: School Illustration + GEOlyse merged in exact vertical center */}
            <div className="my-auto flex w-full flex-col items-center justify-center py-2">
              {/* Campus Architectural Illustration */}
              <div className="w-full max-w-[48rem] drop-shadow-xl transition-transform hover:scale-[1.01]">
                <ThwsCampusIllustration />
              </div>

              {/* Directly under the school: Centered & 2X Heroic GEOlyse Centerpiece */}
              <div className="mt-3 flex w-full flex-col items-center justify-center text-center sm:mt-5">
                <p className="mb-1 text-[11px] font-bold uppercase tracking-[0.35em] text-white/80 sm:text-xs">
                  {dict.auth.thws_workspace}
                </p>
                <h1 aria-label="GEOlyse" className="leading-none tracking-[-0.075em] text-center">
                  <span className="font-geolyse-geo text-[clamp(6.2rem,12.5vw,10.5rem)] font-bold tracking-[-0.09em] drop-shadow-xl">GEO</span>
                  <span className="font-geolyse-lyse ml-1 sm:ml-2 text-[clamp(6.6rem,13.2vw,11.2rem)] font-semibold tracking-[-0.1em] drop-shadow-xl">lyse</span>
                </h1>
              </div>
            </div>

            {/* Bottom spacer balancing top logo for exact optical center */}
            <div className="h-10 shrink-0 pointer-events-none opacity-0" aria-hidden="true" />
          </div>
        </section>
        <section className="relative flex min-h-0 items-center justify-center overflow-hidden px-6 py-4 sm:px-10 sm:py-7 lg:px-16 lg:py-12">
          <div className="absolute right-5 top-5 sm:right-8 sm:top-8"><LoginControls locale={locale} dict={dict.auth} /></div>
          <div className="w-full max-w-[25rem]">
            <div className="text-center">
            <p aria-label="GEOlyse" className="leading-none tracking-[-0.06em] text-[#e65210]">
              <span className="font-geolyse-geo text-[2.05rem] font-bold tracking-[-0.08em]">GEO</span>
              <span className="font-geolyse-lyse ml-0.5 text-[2.15rem] font-semibold tracking-[-0.09em]">lyse</span>
            </p>
            <h2 className="mt-4 text-3xl font-bold tracking-[-0.04em] text-slate-900 dark:text-white sm:text-4xl">
              {dict.auth.login_title}
              <span className="text-[#f45d12]">.</span>
            </h2>
            </div>
            <div className="mt-6 border-t border-slate-100 pt-6 text-left dark:border-white/10 sm:mt-8 sm:pt-8"><LoginForm dict={dict.auth} locale={locale} /></div>
          </div>
        </section>
      </div>
    </main>
  );
}
