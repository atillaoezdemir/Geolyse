import type { Metadata } from "next";
import { getDictionary } from "@/lib/get-dictionary";
import { LandingNavbar } from "@/components/landing/landing-navbar";
import { ScreenZoomHero } from "@/components/landing/screen-zoom-hero";
import { BentoProductFeatures } from "@/components/landing/bento-product-features";
import { ModernGeoComparison } from "@/components/landing/modern-geo-comparison";
import { GeobotCopilotSection } from "@/components/landing/geobot-copilot-section";
import { LandingWorkflow } from "@/components/landing/landing-workflow";
import { LandingFooter } from "@/components/landing/landing-footer";

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale } = await params;
  const isDe = locale === "de";

  return {
    title: {
      absolute: isDe
        ? "GEOlyse | KI-Sichtbarkeit & Generative Engine Optimization für Hochschulen"
        : "GEOlyse | University Content Intelligence & AI Search Visibility",
    },
    description: isDe
      ? "Die Zukunft der KI-Sichtbarkeit für Hochschulen. Wir analysieren und optimieren Hochschul-Websites für führende generative KI-Suchmaschinen wie Perplexity, ChatGPT und Gemini."
      : "Engineering AI Search for Higher Education. Auditing and elevating university digital presence so AI engines cite your academic programs with authority.",
  };
}

export default async function LandingPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  const dict = await getDictionary(locale);
  const isDe = locale === "de";

  return (
    <div className="min-h-screen bg-[#f8fafc] text-slate-900 dark:bg-[#050709] dark:text-[#e1e0cc] antialiased selection:bg-[#f45d12]/30 selection:text-[#f45d12] dark:selection:text-white relative transition-colors">
      {/* GLOBAL PERSISTENT FLOATING NAVBAR (Stays visible across all sections) */}
      <LandingNavbar locale={locale} isDe={isDe} />

      {/* 1. CINEMATIC VIDEO ZOOM INTO WORKSTATION DISPLAY */}
      <ScreenZoomHero locale={locale} isDe={isDe} />

      {/* 2. 21ST.DEV STYLE BENTO PRODUCT FEATURES */}
      <BentoProductFeatures isDe={isDe} />

      {/* 3. CLEAN & MINIMALIST GEO VS SEO PARADIGM SHIFT */}
      <ModernGeoComparison isDe={isDe} />

      {/* 4. AUTONOMOUS GEOBOT AI COPILOT & INSIDER CHAT MOCKUP */}
      <GeobotCopilotSection isDe={isDe} locale={locale} />

      {/* 5. 3-STEP PLATFORM WORKFLOW */}
      <LandingWorkflow isDe={isDe} />

      {/* 6. THWS RESEARCH COLLABORATION & FOOTER */}
      <LandingFooter locale={locale} dict={dict.landing} />
    </div>
  );
}
