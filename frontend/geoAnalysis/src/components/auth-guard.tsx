"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { ensureAuthenticated } from "@/lib/auth";

export function AuthGuard({ children, locale }: { children: React.ReactNode; locale: string }) {
  const router = useRouter();
  const [isAuthenticated, setIsAuthenticated] = useState(false);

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
    return (
      <div className="flex min-h-screen items-center justify-center bg-background text-sm text-muted-foreground">
        Oturum doğrulanıyor...
      </div>
    );
  }

  return children;
}
