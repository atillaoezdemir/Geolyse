import type { Metadata } from "next";
import "../globals.css";
import { ThemeProvider } from "@/components/theme-provider";
import { NextIntlClientProvider } from 'next-intl';
import { getMessages } from 'next-intl/server';
import { notFound } from 'next/navigation';
import { cookies } from 'next/headers';

export const metadata: Metadata = {
  title: "GEOlyse | University content intelligence",
  description: "University website content intelligence and research workspace",
  icons: {
    icon: "/favicon.ico",
    shortcut: "/favicon.ico",
    apple: "/apple-icon.png",
  },
};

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
      <head>
        <script
          dangerouslySetInnerHTML={{
            __html: `
              (function() {
                try {
                  var m = document.cookie.match(/(?:^|;\\s*)(?:geolyse_theme|theme)=([^;]+)/);
                  var t = m ? m[1] : localStorage.getItem('theme');
                  if (t === 'dark' || (!t && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
                    document.documentElement.classList.add('dark');
                    document.documentElement.style.colorScheme = 'dark';
                    document.documentElement.style.backgroundColor = '#101820';
                    if (!m) {
                      document.cookie = 'geolyse_theme=dark; path=/; max-age=31536000; SameSite=Lax';
                      document.cookie = 'theme=dark; path=/; max-age=31536000; SameSite=Lax';
                    }
                  } else if (t === 'light') {
                    document.documentElement.classList.remove('dark');
                    document.documentElement.style.colorScheme = 'light';
                    document.documentElement.style.backgroundColor = '#f3f6f9';
                    if (!m) {
                      document.cookie = 'geolyse_theme=light; path=/; max-age=31536000; SameSite=Lax';
                      document.cookie = 'theme=light; path=/; max-age=31536000; SameSite=Lax';
                    }
                  }
                } catch(e) {}
              })();
            `,
          }}
        />
      </head>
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
