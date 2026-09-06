import Link from "next/link";
import Image from "next/image";
import { Mail, MapPin, GraduationCap, ArrowUpRight } from "lucide-react";
import { Button } from "@/components/ui/button";

interface LandingFooterProps {
  locale: string;
  dict: {
    contact: {
      badge: string;
      title: string;
      subtitle: string;
      thws_project: string;
      thws_desc: string;
      email_label: string;
      email_value: string;
      location_label: string;
      location_value: string;
    };
    footer: {
      tagline: string;
      copyright: string;
      privacy: string;
      terms: string;
      imprint: string;
    };
  };
}

export function LandingFooter({ locale, dict }: LandingFooterProps) {
  return (
    <footer className="border-t border-slate-200/80 bg-[#f1f5f9] text-slate-800 dark:border-white/10 dark:bg-[#070a0d] dark:text-white transition-colors">
      {/* Contact & THWS Collaboration Section */}
      <div id="contact" className="container mx-auto px-4 sm:px-6 lg:px-8 py-20 sm:py-24 max-w-6xl">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          
          {/* Left Column: Academic Research Details */}
          <div className="lg:col-span-7 space-y-6">
            <div className="inline-flex items-center gap-2 rounded-full border border-slate-300/80 bg-white/90 px-3.5 py-1.5 text-xs font-semibold text-[#f45d12] shadow-xs dark:border-white/15 dark:bg-white/5">
              <GraduationCap className="size-4" />
              <span>{dict.contact.badge}</span>
            </div>

            <h2 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white">
              {dict.contact.title}
            </h2>

            <p className="text-base text-slate-600 dark:text-white/60 leading-relaxed max-w-2xl">
              {dict.contact.subtitle}
            </p>

            <div className="rounded-3xl border border-slate-200/80 bg-white/95 text-slate-900 dark:border-white/10 dark:bg-[#0e1217]/90 dark:text-white p-6 shadow-lg dark:shadow-xl space-y-4 max-w-xl">
              <div className="flex items-center gap-3.5">
                <div className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-white p-1.5 shadow-sm border border-slate-200/80 dark:border-white/10 dark:bg-white/10">
                  <Image
                    src="/brand/thws-logo.png"
                    alt="THWS Logo"
                    width={36}
                    height={36}
                    className="object-contain"
                  />
                </div>
                <div>
                  <h4 className="text-sm font-bold text-slate-900 dark:text-white">{dict.contact.thws_project}</h4>
                  <p className="text-xs text-slate-500 dark:text-white/50">
                    {locale === "de"
                      ? "Technische Hochschule Würzburg-Schweinfurt"
                      : "Technical University of Applied Sciences Würzburg-Schweinfurt"}
                  </p>
                </div>
              </div>
              <p className="text-xs text-slate-600 dark:text-white/60 leading-relaxed">
                {dict.contact.thws_desc}
              </p>
            </div>
          </div>

          {/* Right Column: Contact Cards & Portal Entry */}
          <div className="lg:col-span-5 space-y-4">
            {/* Email Card */}
            <a
              href={`mailto:${dict.contact.email_value}`}
              className="group flex items-center justify-between rounded-2xl border border-slate-200/80 bg-white/95 p-5 shadow-sm transition-all hover:border-[#f45d12]/50 dark:border-white/10 dark:bg-[#0e1217]/90 dark:hover:border-[#f45d12]/50"
            >
              <div className="flex items-center gap-4">
                <div className="flex size-11 items-center justify-center rounded-xl bg-slate-100 text-slate-700 group-hover:bg-[#f45d12]/20 group-hover:text-[#f45d12] dark:bg-white/5 dark:text-white/80 transition-colors">
                  <Mail className="size-5" />
                </div>
                <div>
                  <p className="text-xs font-medium text-slate-500 dark:text-white/50">{dict.contact.email_label}</p>
                  <p className="text-sm font-bold text-slate-900 dark:text-white mt-0.5">{dict.contact.email_value}</p>
                </div>
              </div>
              <ArrowUpRight className="size-4 text-slate-400 group-hover:text-[#f45d12] dark:text-white/40 transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" />
            </a>

            {/* Location Card */}
            <div className="flex items-center gap-4 rounded-2xl border border-slate-200/80 bg-white/95 p-5 shadow-sm dark:border-white/10 dark:bg-[#0e1217]/90">
              <div className="flex size-11 items-center justify-center rounded-xl bg-slate-100 text-slate-700 dark:bg-white/5 dark:text-white/80">
                <MapPin className="size-5" />
              </div>
              <div>
                <p className="text-xs font-medium text-slate-500 dark:text-white/50">{dict.contact.location_label}</p>
                <p className="text-sm font-bold text-slate-900 dark:text-white mt-0.5">{dict.contact.location_value}</p>
              </div>
            </div>

            {/* Direct Platform CTA */}
            <div className="pt-2">
              <Button asChild size="lg" className="w-full gap-2 bg-[#f45d12] hover:bg-[#ff792a] text-white shadow-lg shadow-[#f45d12]/20 font-bold cursor-pointer">
                <Link href={`/${locale}/auth/login`}>
                  <span>{locale === "de" ? "GEOlyse-Arbeitsbereich öffnen" : "Access GEOlyse Workspace"}</span>
                  <ArrowUpRight className="size-4" />
                </Link>
              </Button>
            </div>
          </div>

        </div>
      </div>

      {/* Sub-footer / Legal & Copyright */}
      <div className="border-t border-slate-200/80 py-8 bg-slate-200/60 dark:border-white/10 dark:bg-black/40">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8 max-w-6xl flex flex-col sm:flex-row items-center justify-between gap-6 text-xs text-slate-500 dark:text-white/50">
          <div className="flex items-center gap-3">
            <Link href={`/${locale}`} className="leading-none tracking-[-0.06em] flex items-center">
              <span className="font-geolyse-geo text-2xl sm:text-3xl font-black tracking-[-0.08em] text-[#f45d12]">GEO</span>
              <span className="font-geolyse-lyse text-2xl sm:text-3xl ml-0.5 font-bold tracking-[-0.09em] text-slate-900 dark:text-white">lyse</span>
            </Link>
            <span className="text-slate-300 dark:text-white/20">·</span>
            <span className="text-slate-600 dark:text-white/60">{dict.footer.tagline}</span>
          </div>

          <p>{dict.footer.copyright}</p>

          <div className="flex items-center gap-5 font-medium">
            <Link href={`/${locale}/privacy`} className="hover:text-slate-900 dark:hover:text-white transition-colors">
              {dict.footer.privacy}
            </Link>
            <Link href={`/${locale}/terms`} className="hover:text-slate-900 dark:hover:text-white transition-colors">
              {dict.footer.terms}
            </Link>
            <Link href={`/${locale}/imprint`} className="hover:text-slate-900 dark:hover:text-white transition-colors">
              {dict.footer.imprint}
            </Link>
          </div>
        </div>
      </div>
    </footer>
  );
}
