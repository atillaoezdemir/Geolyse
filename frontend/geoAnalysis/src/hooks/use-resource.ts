"use client";

import { useCallback, useEffect, useState } from "react";

export interface AsyncResource<T> { data: T | null; isLoading: boolean; error: string | null; reload: () => void; }

export function useResource<T>(loader: () => Promise<T>, enabled = true): AsyncResource<T> {
  const [data, setData] = useState<T | null>(null);
  const [isLoading, setLoading] = useState(enabled);
  const [error, setError] = useState<string | null>(null);
  const [version, setVersion] = useState(0);
  const reload = useCallback(() => setVersion((current) => current + 1), []);
  useEffect(() => { if (!enabled) { setLoading(false); return; } let live = true; setLoading(true); setError(null); loader().then((value) => { if (live) setData(value); }).catch((reason: unknown) => { if (live) setError(reason instanceof Error ? reason.message : "Request failed"); }).finally(() => { if (live) setLoading(false); }); return () => { live = false; }; }, [enabled, loader, version]);
  return { data, isLoading, error, reload };
}
