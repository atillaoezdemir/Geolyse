import { AlertCircle, LoaderCircle } from "lucide-react";

export function ResourceState({
  loading,
  error,
  empty = false,
  onRetry,
  loadingLabel = "Loading project data...",
  errorTitle = "Project data could not be loaded",
  retryLabel = "Retry",
}: {
  loading: boolean;
  error: string | null;
  empty?: boolean;
  onRetry?: () => void;
  loadingLabel?: string;
  errorTitle?: string;
  retryLabel?: string;
}) {
  if (loading) {
    return (
      <div className="flex min-h-48 items-center justify-center gap-3 text-sm text-muted-foreground">
        <LoaderCircle className="animate-spin" size={18} /> {loadingLabel}
      </div>
    );
  }
  if (error) {
    return (
      <div className="rounded-lg border border-destructive/30 bg-destructive/5 p-5 text-sm">
        <div className="flex items-center gap-2 font-medium text-destructive">
          <AlertCircle size={18} /> {errorTitle}
        </div>
        <p className="mt-2 text-muted-foreground">{error}</p>
        {onRetry && (
          <button className="mt-4 rounded-md border px-3 py-2" type="button" onClick={onRetry}>
            {retryLabel}
          </button>
        )}
      </div>
    );
  }
  if (empty) {
    return (
      <div className="rounded-lg border border-dashed p-8 text-center text-sm text-muted-foreground">
        No project data is available yet.
      </div>
    );
  }
  return null;
}

export function formatTimestamp(value: string | null, locale = "en"): string {
  if (!value) return "Not available";
  const dateLocale = locale.startsWith("de") ? "de-DE" : "en-GB";
  return new Intl.DateTimeFormat(dateLocale, { dateStyle: "medium", timeStyle: "short" }).format(
    new Date(value),
  );
}
