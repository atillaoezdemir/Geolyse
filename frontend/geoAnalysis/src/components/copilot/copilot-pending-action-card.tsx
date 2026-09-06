"use client";

import { useState, useEffect } from "react";
import { AlertCircle, ArrowUpRight, CheckCircle2, Clock, Loader2, Play, RotateCcw, XCircle } from "lucide-react";
import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import type { CopilotPendingAction } from "@/api/types";
import { useCopilot } from "@/hooks/use-copilot";
import { ConfirmDialog } from "@/components/ui/confirm-dialog";
import { cn } from "@/lib/utils";

interface CopilotPendingActionCardProps {
  pendingAction: CopilotPendingAction;
}

export function CopilotPendingActionCard({ pendingAction }: CopilotPendingActionCardProps) {
  const t = useTranslations("copilot");
  const { confirmAction, cancelAction } = useCopilot();
  const router = useRouter();

  const [isConfirmOpen, setIsConfirmOpen] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [timeRemaining, setTimeRemaining] = useState<string>("");
  const [isExpired, setIsExpired] = useState(false);

  // Expiration countdown
  useEffect(() => {
    const updateCountdown = () => {
      const expires = new Date(pendingAction.expires_at).getTime();
      const now = Date.now();
      const diff = expires - now;

      if (diff <= 0) {
        setIsExpired(true);
        setTimeRemaining("00:00");
        return;
      }

      const minutes = Math.floor(diff / 60000);
      const seconds = Math.floor((diff % 60000) / 1000);
      setTimeRemaining(`${minutes}:${seconds < 10 ? "0" : ""}${seconds}`);
    };

    updateCountdown();
    const interval = setInterval(updateCountdown, 1000);
    return () => clearInterval(interval);
  }, [pendingAction.expires_at]);

  const handleConfirm = async () => {
    setIsProcessing(true);
    try {
      await confirmAction(pendingAction.id, pendingAction.confirmation_token);
    } finally {
      setIsProcessing(false);
      setIsConfirmOpen(false);
    }
  };

  const handleCancel = async () => {
    setIsProcessing(true);
    try {
      await cancelAction(pendingAction.id);
    } finally {
      setIsProcessing(false);
    }
  };

  const status = pendingAction.status;
  const isTimeExpired = isExpired;
  const isActionExpired = status === "expired" || (status === "offered" && isTimeExpired);
  const isSucceeded = status === "succeeded";
  const isFailed = status === "failed";
  const isCancelled = status === "cancelled";
  const isConfirmed = status === "confirmed" || isProcessing;
  const isOffered = status === "offered" && !isTimeExpired && !isProcessing;

  const cardBorderBg = isSucceeded
    ? "border-emerald-500/30 bg-emerald-500/5"
    : isFailed
      ? "border-destructive/30 bg-destructive/5"
      : isCancelled
        ? "border-border/60 bg-muted/20"
        : isActionExpired
          ? "border-amber-500/30 bg-amber-500/5"
          : "border-primary/30 bg-primary/5";

  const headerIcon = isSucceeded ? (
    <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600 dark:text-emerald-400" />
  ) : isFailed ? (
    <AlertCircle className="h-3.5 w-3.5 text-destructive" />
  ) : isCancelled ? (
    <XCircle className="h-3.5 w-3.5 text-muted-foreground" />
  ) : isActionExpired ? (
    <AlertCircle className="h-3.5 w-3.5 text-amber-600 dark:text-amber-400" />
  ) : (
    <Play className="h-3.5 w-3.5 text-primary" />
  );

  return (
    <div className={cn("mt-3 rounded-2xl border p-3.5 shadow-2xs transition-colors", cardBorderBg)}>
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-1.5 text-xs font-semibold text-foreground/90">
          {headerIcon}
          <span>{t("pending_action_title")}</span>
        </div>
        {isOffered && (
          <div className="flex items-center gap-1 text-[11px] font-mono text-muted-foreground">
            <Clock className="h-3 w-3" />
            <span>{t("pending_action_expires", { time: timeRemaining })}</span>
          </div>
        )}
      </div>

      <p className="mt-2 text-xs text-foreground/90 font-medium leading-relaxed">
        {pendingAction.description}
      </p>

      {pendingAction.preview && (
        <div className="mt-3 space-y-2 rounded-xl border border-border/70 bg-background/70 p-3 text-xs">
          <p className="font-semibold text-foreground">{pendingAction.preview.title}</p>
          <p className="text-muted-foreground">{pendingAction.preview.target}</p>
          <ul className="list-disc space-y-1 pl-4 text-muted-foreground">
            {pendingAction.preview.changes.map((change) => <li key={change}>{change}</li>)}
          </ul>
          <p className="text-muted-foreground">{pendingAction.preview.impact}</p>
          {pendingAction.preview.reversible && (
            <p className="flex items-center gap-1 text-emerald-700 dark:text-emerald-300"><RotateCcw className="h-3 w-3" />{t("pending_action_reversible")}</p>
          )}
          {pendingAction.preview.may_start_processing && <p className="text-amber-700 dark:text-amber-300">{t("pending_action_processing_impact")}</p>}
        </div>
      )}

      {/* Action States / Buttons */}
      <div className="mt-3 flex items-center justify-end gap-2">
        {isConfirmed ? (
          <div className="flex items-center gap-1.5 text-xs font-medium text-primary">
            <Loader2 className="h-4 w-4 animate-spin" />
            <span>{t("pending_action_processing")}</span>
          </div>
        ) : isSucceeded ? (
          <div className="flex items-center gap-2 text-xs font-semibold text-emerald-600 dark:text-emerald-400">
            <span className="flex items-center gap-1.5"><CheckCircle2 className="h-4 w-4" />{t("pending_action_success")}</span>
            {pendingAction.preview?.follow_up_href && <button type="button" onClick={() => router.push(pendingAction.preview?.follow_up_href || "/")} className="inline-flex items-center gap-1 underline">{t("pending_action_open_result")}<ArrowUpRight className="h-3 w-3" /></button>}
          </div>
        ) : isFailed ? (
          <div className="flex items-center gap-1.5 text-xs font-medium text-destructive">
            <AlertCircle className="h-4 w-4" />
            <span>{t("pending_action_failed")}</span>
          </div>
        ) : isCancelled ? (
          <div className="flex items-center gap-1.5 text-xs font-medium text-muted-foreground">
            <XCircle className="h-4 w-4" />
            <span>{t("pending_action_cancelled")}</span>
          </div>
        ) : isActionExpired ? (
          <div className="flex items-center gap-1.5 text-xs font-medium text-amber-600 dark:text-amber-400">
            <AlertCircle className="h-4 w-4" />
            <span>{t("pending_action_expired")}</span>
          </div>
        ) : (
          <>
            <button
              type="button"
              onClick={handleCancel}
              disabled={isProcessing}
              className="rounded-xl border border-border bg-background px-3 py-1.5 text-xs font-medium text-muted-foreground transition-colors hover:bg-muted hover:text-foreground disabled:opacity-50"
            >
              {t("pending_action_cancel")}
            </button>
            <button
              type="button"
              onClick={() => setIsConfirmOpen(true)}
              disabled={isProcessing}
              className="rounded-xl bg-primary px-3.5 py-1.5 text-xs font-medium text-primary-foreground shadow-xs transition-opacity hover:opacity-90 disabled:opacity-50"
            >
              {t("pending_action_confirm")}
            </button>
          </>
        )}
      </div>

      {/* Confirmation Modal */}
      <ConfirmDialog
        isOpen={isConfirmOpen}
        onClose={() => setIsConfirmOpen(false)}
        onConfirm={handleConfirm}
        isLoading={isProcessing}
        title={t("pending_action_confirm_dialog_title")}
        description={
          <div className="space-y-2">
            <p className="text-sm text-foreground/90">
              {pendingAction.description}
            </p>
            <p className="text-xs text-muted-foreground">
              {t("pending_action_confirm_dialog_desc")}
            </p>
          </div>
        }
        confirmLabel={t("pending_action_confirm")}
        cancelLabel={t("pending_action_cancel")}
        tone="primary"
      />
    </div>
  );
}
