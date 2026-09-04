"use client";

import React from "react";
import { Check, Edit3, Plus, RotateCcw } from "lucide-react";
import { cn } from "@/lib/utils";

interface DashboardToolbarProps {
  isEditMode: boolean;
  locale?: string;
  onToggleEdit: () => void;
  onOpenAddModal: () => void;
  onResetLayout: () => void;
  className?: string;
}

export function DashboardToolbar({
  isEditMode,
  locale = "en",
  onToggleEdit,
  onOpenAddModal,
  onResetLayout,
  className,
}: DashboardToolbarProps) {
  const isDe = locale === "de";

  return (
    <div
      className={cn(
        "flex flex-wrap items-center gap-2 rounded-2xl border bg-background/80 p-1.5 backdrop-blur-md shadow-xs transition-all duration-200",
        isEditMode && "border-primary/50 ring-2 ring-primary/20 bg-background",
        className,
      )}
    >
      {isEditMode ? (
        <>
          <button
            type="button"
            onClick={onOpenAddModal}
            className="inline-flex items-center gap-1.5 rounded-xl bg-primary px-3 py-1.5 text-xs font-semibold text-primary-foreground shadow-xs transition hover:opacity-90 cursor-pointer"
          >
            <Plus size={14} />
            <span>{isDe ? "Widget hinzufügen" : "Add Widget"}</span>
          </button>

          <button
            type="button"
            onClick={onResetLayout}
            className="inline-flex items-center gap-1.5 rounded-xl border bg-card px-3 py-1.5 text-xs font-semibold text-muted-foreground hover:bg-muted hover:text-foreground shadow-xs transition cursor-pointer"
            title={isDe ? "Standard-Dashboard-Layout wiederherstellen" : "Reset all widgets to default layout"}
          >
            <RotateCcw size={13} />
            <span className="hidden sm:inline">{isDe ? "Standard wiederherstellen" : "Reset to Default"}</span>
          </button>

          <button
            type="button"
            onClick={onToggleEdit}
            className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-1.5 text-xs font-semibold text-white shadow-xs transition hover:bg-emerald-700 cursor-pointer"
          >
            <Check size={14} />
            <span>{isDe ? "Fertig anpassen" : "Done Editing"}</span>
          </button>
        </>
      ) : (
        <button
          type="button"
          onClick={onToggleEdit}
          className="inline-flex items-center gap-1.5 rounded-xl border border-input/60 bg-background px-3 py-1.5 text-xs font-semibold text-muted-foreground hover:bg-muted hover:text-foreground shadow-xs transition cursor-pointer"
          title={isDe ? "Dashboard-Layout anpassen, verschieben oder skalieren" : "Customize dashboard layout, drag and resize widgets"}
        >
          <Edit3 size={13} />
          <span>{isDe ? "Dashboard anpassen" : "Customize Dashboard"}</span>
        </button>
      )}
    </div>
  );
}
