"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { ensureAuthenticated, hasAccessToken } from "@/lib/auth";

export function AuthGuard({ children, locale }: { children: React.ReactNode; locale: string }) {
  const router = useRouter();
  const [isAuthenticated, setIsAuthenticated] = useState(() => hasAccessToken());

  useEffect(() => {
    let active = true;
    ensureAuthenticated()
      .then(() => {
        if (active) setIsAuthenticated(true);
      })
      .catch(() => {
        if (active) router.replace(`/${locale}/auth/login`);
      });
    return () => {
      active = false;
    };
  }, [locale, router]);

  if (!isAuthenticated) {
    const isDe = locale === "de";
    return (
      <div className="flex min-h-screen items-center justify-center bg-background text-sm text-muted-foreground animate-in fade-in-0 duration-200">
        <div className="flex flex-col items-center gap-3">
          <div className="size-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
          <span>{isDe ? "Sitzung wird überprüft…" : "Verifying session…"}</span>
        </div>
      </div>
    );
  }

  return children;
}
