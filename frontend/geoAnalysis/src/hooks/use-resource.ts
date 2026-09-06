"use client";

import { useCallback, useEffect, useRef, useState } from "react";

export interface AsyncResource<T> {
  data: T | null;
  isLoading: boolean;
  isRefreshing: boolean;
  error: string | null;
  reload: () => void;
  mutate: (updater: T | ((prev: T | null) => T | null)) => void;
}

interface CacheEntry<T> {
  data: T;
  timestamp: number;
}

const memoryCache = new Map<string, CacheEntry<unknown>>();

export function clearResourceCache(keyOrPrefix?: string) {
  if (keyOrPrefix) {
    for (const k of Array.from(memoryCache.keys())) {
      if (k === keyOrPrefix || k.startsWith(keyOrPrefix)) {
        memoryCache.delete(k);
      }
    }
  } else {
    memoryCache.clear();
  }
}

export function invalidateResources(options?: { prefix?: string; key?: string }) {
  clearResourceCache(options?.key || options?.prefix);
  if (typeof window !== "undefined") {
    window.dispatchEvent(
      new CustomEvent("geolyse:invalidate-resource", { detail: options || {} }),
    );
  }
}

export function useResource<T>(
  loader: () => Promise<T>,
  enabled = true,
  cacheKey?: string,
): AsyncResource<T> {
  const resolvedKey =
    cacheKey || (loader.name && loader.name !== "anonymous" && loader.name !== "" ? `fn_${loader.name}` : undefined);
  const cached = resolvedKey ? (memoryCache.get(resolvedKey) as CacheEntry<T> | undefined) : undefined;

  const [data, setData] = useState<T | null>(cached?.data ?? null);
  const [isLoading, setLoading] = useState<boolean>(enabled && !cached);
  const [isRefreshing, setRefreshing] = useState<boolean>(Boolean(cached));
  const [error, setError] = useState<string | null>(null);
  const [version, setVersion] = useState(0);
  const hasLoadedRef = useRef(Boolean(cached));

  const reload = useCallback(() => {
    if (resolvedKey) {
      memoryCache.delete(resolvedKey);
    }
    setVersion((current) => current + 1);
  }, [resolvedKey]);

  const mutate = useCallback(
    (updater: T | ((prev: T | null) => T | null)) => {
      setData((prev) => {
        const next =
          typeof updater === "function"
            ? (updater as (prev: T | null) => T | null)(prev)
            : updater;
        if (resolvedKey && next !== null) {
          memoryCache.set(resolvedKey, { data: next, timestamp: Date.now() });
        }
        return next;
      });
    },
    [resolvedKey],
  );

  useEffect(() => {
    if (!enabled) {
      setLoading(false);
      setRefreshing(false);
      return;
    }

    let live = true;
    if (!hasLoadedRef.current) {
      setLoading(true);
    } else {
      setRefreshing(true);
    }
    setError(null);

    loader()
      .then((value) => {
        if (live) {
          setData(value);
          hasLoadedRef.current = true;
          if (resolvedKey) {
            memoryCache.set(resolvedKey, { data: value, timestamp: Date.now() });
          }
        }
      })
      .catch((reason: unknown) => {
        if (live) {
          setError(reason instanceof Error ? reason.message : "Request failed");
        }
      })
      .finally(() => {
        if (live) {
          setLoading(false);
          setRefreshing(false);
        }
      });

    return () => {
      live = false;
    };
  }, [enabled, loader, version, resolvedKey]);

  useEffect(() => {
    if (typeof window === "undefined") return;
    const handleInvalidate = (event: Event) => {
      const customEvent = event as CustomEvent<{ prefix?: string; key?: string }>;
      const { prefix, key } = customEvent.detail || {};
      if (!prefix && !key) {
        reload();
        return;
      }
      if (key && resolvedKey === key) {
        reload();
        return;
      }
      if (prefix && resolvedKey && resolvedKey.startsWith(prefix)) {
        reload();
        return;
      }
      if (!resolvedKey && !key) {
        reload();
      }
    };

    window.addEventListener("geolyse:invalidate-resource", handleInvalidate);
    return () => window.removeEventListener("geolyse:invalidate-resource", handleInvalidate);
  }, [resolvedKey, reload]);

  return { data, isLoading, isRefreshing, error, reload, mutate };
}
