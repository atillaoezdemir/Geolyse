import type { Metadata } from "next";
import "../globals.css";
import { ThemeProvider } from "@/components/theme-provider";
import { NextIntlClientProvider } from 'next-intl';
import { getMessages } from 'next-intl/server';
import { notFound } from 'next/navigation';
import { cookies } from 'next/headers';

export async function generateMetadata({
  params,
}: {
  params: Promise<{ locale: string }>;
}): Promise<Metadata> {
  const { locale } = await params;
  const isDe = locale === "de";

  return {
    title: {
      default: isDe
        ? "GEOlyse | KI-Sichtbarkeit & GEO für Hochschulen"
        : "GEOlyse | University Content Intelligence & AI Search",
      template: "%s | GEOlyse",
    },
    description: isDe
      ? "Plattform zur Evaluierung, Diagnose und Steigerung der Zitationsautorität von Hochschulen in generativen KI-Suchmaschinen (Perplexity, ChatGPT, Gemini)."
      : "Research platform evaluating and elevating academic institution visibility and citation authority across generative AI engines.",
    icons: {
      icon: "/favicon.ico",
      shortcut: "/favicon.ico",
      apple: "/apple-icon.png",
    },
  };
}

export default async function LocaleLayout({
  children,
  params,
}: {
  children: React.ReactNode;
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  
  // Ensure that the incoming `locale` is valid
  if (!['en', 'de'].includes(locale)) {
    notFound();
  }

  const [messages, cookieStore] = await Promise.all([
    getMessages(),
    cookies(),
  ]);

  const themeCookie = cookieStore.get("geolyse_theme")?.value ?? cookieStore.get("theme")?.value;
  const isDark = themeCookie === "dark";

  return (
    <html
      lang={locale}
      className={isDark ? "dark" : ""}
      style={{
        colorScheme: isDark ? "dark" : "light",
        backgroundColor: isDark ? "#101820" : "#f3f6f9",
      }}
      suppressHydrationWarning
    >
      <body className="antialiased font-lexend" suppressHydrationWarning>
        <NextIntlClientProvider messages={messages}>
          <ThemeProvider
            attribute="class"
            defaultTheme={themeCookie || "light"}
            enableSystem={false}
            enableColorScheme={false}
            disableTransitionOnChange
          >
            {children}
          </ThemeProvider>
        </NextIntlClientProvider>
      </body>
    </html>
  );
}
