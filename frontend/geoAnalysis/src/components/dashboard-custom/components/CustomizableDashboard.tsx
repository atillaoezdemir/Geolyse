"use client";

import React, { useState } from "react";
import { DashboardContextMap, DashboardScope, UserWidgetItem } from "../types";
import { useDashboardLayoutEngine } from "../hooks/useDashboardLayoutEngine";
import { DashboardToolbar } from "./DashboardToolbar";
import { WidgetContainerCard } from "./WidgetContainerCard";
import { AddWidgetModal } from "./AddWidgetModal";
import { GridBackground } from "./GridBackground";
import { UniversalWidgetRenderer } from "../renderer/UniversalWidgetRenderer";
import { cn } from "@/lib/utils";

interface CustomizableDashboardProps<S extends DashboardScope> {
  scope: S;
  scopeId?: string;
  layoutPreset?: UserWidgetItem[];
  contextData: DashboardContextMap[S];
  headerExtra?: React.ReactNode;
  className?: string;
  isEditMode?: boolean;
  onToggleEditMode?: (editing: boolean) => void;
  hideToolbarWhenNotEditing?: boolean;
}

export function CustomizableDashboard<S extends DashboardScope>({
  scope,
  scopeId = "default",
  layoutPreset,
  contextData,
  headerExtra,
  className,
  isEditMode: externalIsEditMode,
  onToggleEditMode,
  hideToolbarWhenNotEditing = false,
}: CustomizableDashboardProps<S>) {
  const containerRef = React.useRef<HTMLDivElement>(null);
  const {
    widgets,
    activeDrag,
    isEditMode: internalIsEditMode,
    setIsEditMode: internalSetIsEditMode,
    startDragCard,
    addWidget,
    removeWidget,
    customResize2DBlocks,
    moveWidgetOrder,
    resetToDefault,
    availableWidgets,
    canvasHeight,
    gridMath,
    maxRow,
  } = useDashboardLayoutEngine(scope, scopeId, containerRef, layoutPreset);

  const isControlled = externalIsEditMode !== undefined;
  const isEditMode = isControlled ? externalIsEditMode : internalIsEditMode;

  const handleToggleEdit = React.useCallback(() => {
    const nextVal = !isEditMode;
    if (onToggleEditMode) onToggleEditMode(nextVal);
    internalSetIsEditMode(nextVal);
  }, [isEditMode, onToggleEditMode, internalSetIsEditMode]);

  // Sync internal state if external changes
  React.useEffect(() => {
    if (externalIsEditMode !== undefined && externalIsEditMode !== internalIsEditMode) {
      internalSetIsEditMode(externalIsEditMode);
    }
  }, [externalIsEditMode, internalIsEditMode, internalSetIsEditMode]);

  const [isAddModalOpen, setIsAddModalOpen] = useState(false);
  const [highlightedInstanceId, setHighlightedInstanceId] = useState<string | null>(null);
  const locale = contextData.locale || "en";

  const handleSelectWidget = (def: any) => {
    const newId = addWidget(def);
    setIsAddModalOpen(false);

    if (newId) {
      setHighlightedInstanceId(newId);
      // Wait for layout calculation and DOM render to scroll directly to the newly added widget
      setTimeout(() => {
        const el = document.getElementById(`widget-instance-${newId}`);
        if (el) {
          el.scrollIntoView({ behavior: "smooth", block: "center" });
        }
      }, 120);

      setTimeout(() => {
        setHighlightedInstanceId(null);
      }, 2800);
    }
  };

  const showToolbarRow = Boolean(headerExtra) || isEditMode || !hideToolbarWhenNotEditing;

  return (
    <div className={cn("w-full space-y-4 pb-12", className)}>
      {/* Top Floating/Sticky Toolbar Row */}
      {showToolbarRow && (
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            {headerExtra}
          </div>

          <DashboardToolbar
            isEditMode={isEditMode}
            locale={locale}
            onToggleEdit={handleToggleEdit}
            onOpenAddModal={() => setIsAddModalOpen(true)}
            onResetLayout={resetToDefault}
          />
        </div>
      )}

      {/* 2D Coordinate Absolute Canvas Container */}
      <div
        ref={containerRef}
        className="relative w-full rounded-3xl transition-all select-none"
        style={{
          minHeight: `${canvasHeight}px`,
        }}
      >
        {isEditMode && (
          <GridBackground
            gridMath={gridMath}
            totalRows={maxRow + 3}
          />
        )}

        {/* Active Drag Slot Ghost Highlight */}
        {activeDrag && (
          <div
            style={{
              position: "absolute",
              transform: `translate3d(${activeDrag.previewX}px, ${activeDrag.previewY}px, 0)`,
              width: `${activeDrag.widthPx}px`,
              height: `${activeDrag.heightPx}px`,
              pointerEvents: "none",
              zIndex: 35,
            }}
            className="rounded-3xl border-2 border-dashed border-primary bg-primary/10 shadow-2xl ring-4 ring-primary/30 flex flex-col items-center justify-center gap-1 select-none animate-pulse"
          >
            <span className="text-xs font-bold text-primary">{activeDrag.title}</span>
            <span className="text-[10px] font-mono text-primary/80">
              Col {activeDrag.previewCol + 1} · Row {activeDrag.previewRow + 1}
            </span>
          </div>
        )}

        {widgets.map((item: UserWidgetItem) => (
          <WidgetContainerCard
            key={item.instanceId}
            item={item}
            gridMath={gridMath}
            isEditMode={isEditMode}
            locale={locale}
            isHighlighted={item.instanceId === highlightedInstanceId}
            onRemove={() => removeWidget(item.instanceId)}
            onResize={(colSpan, rowSpan) =>
              customResize2DBlocks(item.instanceId, colSpan, rowSpan)
            }
            onMove={(dir) => moveWidgetOrder(item.instanceId, dir)}
            onStartDrag={(e) => startDragCard(e, item.instanceId)}
          >
            <UniversalWidgetRenderer
              scope={scope}
              widgetId={item.widgetId}
              contextData={contextData}
            />
          </WidgetContainerCard>
        ))}
      </div>

      {/* Add Widget Catalog Modal */}
      <AddWidgetModal
        isOpen={isAddModalOpen}
        scope={scope}
        contextData={contextData}
        locale={locale}
        onClose={() => setIsAddModalOpen(false)}
        availableWidgets={availableWidgets}
        activeWidgets={widgets}
        onSelectWidget={handleSelectWidget}
      />
    </div>
  );
}
