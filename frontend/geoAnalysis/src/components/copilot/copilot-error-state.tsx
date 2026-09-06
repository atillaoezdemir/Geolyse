"use client";

import { AlertTriangle, RefreshCw } from "lucide-react";
import { useTranslations } from "next-intl";

interface CopilotErrorStateProps {
  message: string | null;
  onRetry?: () => void;
}

export function CopilotErrorState({ message, onRetry }: CopilotErrorStateProps) {
  const t = useTranslations("copilot");

  return (
    <div className="mx-4 my-2 rounded-2xl border border-destructive/30 bg-destructive/5 p-3.5 shadow-2xs">
      <div className="flex items-start gap-2.5">
        <AlertTriangle className="h-4 w-4 shrink-0 text-destructive mt-0.5" />
        <div className="flex-1">
          <h4 className="text-xs font-semibold text-destructive">
            {t("error_title")}
          </h4>
          <p className="mt-0.5 text-xs text-muted-foreground leading-relaxed">
            {message || t("error_network")}
          </p>
          {onRetry && (
            <button
              type="button"
              onClick={onRetry}
              className="mt-2.5 inline-flex items-center gap-1.5 rounded-lg border border-destructive/20 bg-background px-2.5 py-1 text-xs font-medium text-foreground transition-colors hover:bg-muted"
            >
              <RefreshCw className="h-3 w-3 text-destructive" />
              <span>{t("error_retry")}</span>
            </button>
          )}
        </div>
      </div>
    </div>
  );
}
