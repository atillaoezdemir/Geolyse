"use client";

import React, { useCallback, useRef, useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  ChevronDown,
  ChevronLeft,
  ChevronRight,
  ChevronUp,
  Maximize2,
  Minimize2,
  Move,
  Trash2,
} from "lucide-react";
import { UserWidgetItem } from "../types";
import { UNIFIED_WIDGET_CATALOG } from "../registry/widgetCatalog";
import {
  GridMath12Col,
  colToPxX,
  rowToPxY,
  colSpanToPxWidth,
  rowSpanToPxHeight,
  TOTAL_COLUMNS,
  MAX_ROW_SPAN,
  BLOCK_HEIGHT,
  BLOCK_GAP,
} from "../hooks/useDashboardLayoutEngine";
import { cn } from "@/lib/utils";

interface WidgetContainerCardProps {
  item: UserWidgetItem;
  gridMath: GridMath12Col;
  isEditMode: boolean;
  locale?: string;
  isHighlighted?: boolean;
  onRemove: () => void;
  onResize: (colSpan: number, rowSpan: number) => void;
  onMove?: (direction: "up" | "down" | "left" | "right") => void;
  onStartDrag?: (e: React.MouseEvent | React.PointerEvent) => void;
  children: React.ReactNode;
}

export function WidgetContainerCard({
  item,
  gridMath,
  isEditMode,
  locale = "en",
  isHighlighted = false,
  onRemove,
  onResize,
  onMove,
  onStartDrag,
  children,
}: WidgetContainerCardProps) {
  const isDe = locale === "de";
  const def = UNIFIED_WIDGET_CATALOG.find((w) => w.id === item.widgetId);
  const title = def?.title || item.widgetId;
  const minSpan = def?.minColSpan ?? 3;
  const minRow = def?.minRowSpan ?? 1;
  const maxRow = def?.maxRowSpan ?? MAX_ROW_SPAN;

  const cardRef = useRef<HTMLDivElement>(null);
  const [isResizing, setIsResizing] = useState(false);
  const [liveColSpan, setLiveColSpan] = useState<number>(item.colSpan);
  const [liveRowSpan, setLiveRowSpan] = useState<number>(item.rowSpan || 2);

  // Sync state when props change
  React.useEffect(() => {
    setLiveColSpan(item.colSpan);
    setLiveRowSpan(item.rowSpan || 2);
  }, [item.colSpan, item.rowSpan]);

  // Active spans (clamped)
  const activeColSpan = Math.max(minSpan, Math.min(TOTAL_COLUMNS, isResizing ? liveColSpan : item.colSpan));
  const activeRowSpan = Math.max(minRow, Math.min(maxRow, isResizing ? liveRowSpan : (item.rowSpan || 2)));

  const handleToggleWidth = () => {
    if (activeColSpan >= TOTAL_COLUMNS) {
      onResize(def?.defaultColSpan || 6, activeRowSpan);
    } else {
      onResize(TOTAL_COLUMNS, activeRowSpan);
    }
  };

  const handleStepCol = (delta: number) => {
    const nextCol = Math.max(minSpan, Math.min(TOTAL_COLUMNS, activeColSpan + delta));
    onResize(nextCol, activeRowSpan);
  };

  const handleStepRow = (delta: number) => {
    const nextRow = Math.max(minRow, Math.min(maxRow, activeRowSpan + delta));
    onResize(activeColSpan, nextRow);
  };

  // ================= 2D BIDIRECTIONAL INTERACTIVE RESIZING =================
  const handleResizePointerDown = useCallback(
    (mode: "both" | "width" | "height") => (e: React.PointerEvent) => {
      e.preventDefault();
      e.stopPropagation();

      const startPointerX = e.clientX;
      const startPointerY = e.clientY;
      const initialCardWidth = item.widthPx ?? colSpanToPxWidth(activeColSpan, gridMath);
      const initialCardHeight = item.heightPx ?? rowSpanToPxHeight(activeRowSpan);

      const colStep = gridMath.oneColWidth + gridMath.colGap;
      const rowStep = BLOCK_HEIGHT + BLOCK_GAP;

      setIsResizing(true);

      const handlePointerMove = (moveEvent: PointerEvent) => {
        if (mode === "both" || mode === "width") {
          const deltaX = moveEvent.clientX - startPointerX;
          const targetWidth = initialCardWidth + deltaX;
          const calculatedCols = Math.round((targetWidth + gridMath.colGap) / colStep);
          const clampedCols = Math.max(minSpan, Math.min(TOTAL_COLUMNS, calculatedCols));
          setLiveColSpan(clampedCols);
        }

        if (mode === "both" || mode === "height") {
          const deltaY = moveEvent.clientY - startPointerY;
          const targetHeight = initialCardHeight + deltaY;
          const calculatedRows = Math.round((targetHeight + BLOCK_GAP) / rowStep);
          const clampedRows = Math.max(minRow, Math.min(maxRow, calculatedRows));
          setLiveRowSpan(clampedRows);
        }
      };

      const handlePointerUp = (upEvent: PointerEvent) => {
        window.removeEventListener("pointermove", handlePointerMove);
        window.removeEventListener("pointerup", handlePointerUp);

        let finalCols = item.colSpan;
        let finalRows = item.rowSpan || 2;

        if (mode === "both" || mode === "width") {
          const deltaX = upEvent.clientX - startPointerX;
          const targetWidth = initialCardWidth + deltaX;
          const calculatedCols = Math.round((targetWidth + gridMath.colGap) / colStep);
          finalCols = Math.max(minSpan, Math.min(TOTAL_COLUMNS, calculatedCols));
        }

        if (mode === "both" || mode === "height") {
          const deltaY = upEvent.clientY - startPointerY;
          const targetHeight = initialCardHeight + deltaY;
          const calculatedRows = Math.round((targetHeight + BLOCK_GAP) / rowStep);
          finalRows = Math.max(minRow, Math.min(maxRow, calculatedRows));
        }

        setIsResizing(false);
        onResize(finalCols, finalRows);
      };

      window.addEventListener("pointermove", handlePointerMove);
      window.addEventListener("pointerup", handlePointerUp);
    },
    [activeColSpan, activeRowSpan, gridMath, item.colSpan, item.heightPx, item.rowSpan, item.widthPx, maxRow, minRow, minSpan, onResize],
  );

  const currentX = item.x ?? colToPxX(item.col ?? 0, gridMath);
  const currentY = item.y ?? rowToPxY(item.row ?? 0);
  const currentW = isResizing ? colSpanToPxWidth(activeColSpan, gridMath) : (item.widthPx ?? colSpanToPxWidth(activeColSpan, gridMath));
  const currentH = isResizing ? rowSpanToPxHeight(activeRowSpan) : (item.heightPx ?? rowSpanToPxHeight(activeRowSpan));

  return (
    <div
      ref={cardRef}
      id={`widget-instance-${item.instanceId}`}
      data-instance-id={item.instanceId}
      data-widget-id={item.widgetId}
      style={{
        position: "absolute",
        transform: `translate3d(${currentX}px, ${currentY}px, 0)`,
        width: `${currentW}px`,
        height: `${currentH}px`,
        transition: isResizing ? "none" : "transform 0.2s cubic-bezier(0.2, 0, 0, 1), width 0.15s ease, height 0.15s ease, box-shadow 0.3s ease",
        zIndex: isResizing ? 40 : isHighlighted ? 30 : 10,
      }}
      className={cn(
        "flex flex-col group/card",
        isEditMode
          ? "rounded-3xl border-2 border-dashed border-primary/40 bg-card/95 shadow-lg ring-2 ring-primary/10 overflow-visible"
          : "rounded-3xl border bg-card shadow-xs overflow-hidden",
        isResizing && "ring-4 ring-primary border-primary select-none",
        isHighlighted && "ring-4 ring-primary border-primary shadow-2xl scale-[1.01] transition-transform duration-300",
      )}
    >
      {/* Edit Mode Floating Toolbar — overlays on top of widget, visible on hover */}
      {isEditMode && (
        <div className="absolute inset-x-0 -top-1 z-50 flex justify-center pointer-events-none opacity-0 group-hover/card:opacity-100 transition-opacity duration-200">
          <div className="pointer-events-auto flex flex-wrap items-center gap-1.5 rounded-2xl bg-card/95 backdrop-blur-md px-2.5 py-1 select-none border border-border shadow-lg">
            {/* Drag Handle & Title */}
            <div
              onMouseDown={(e) => onStartDrag && onStartDrag(e)}
              className="flex items-center gap-1.5 min-w-0 cursor-grab active:cursor-grabbing hover:text-primary transition-colors"
              title={isDe ? "Ziehen, um frei auf dem Grid zu platzieren" : "Drag to freely place on grid"}
            >
              <span className="flex size-5 items-center justify-center rounded-md bg-primary/10 text-primary">
                <Move size={10} />
              </span>
              <span className="truncate text-[10px] font-bold text-foreground max-w-[120px]">{title}</span>
            </div>

            <div className="w-px h-4 bg-border/60 mx-0.5" />

            {/* Quick Shift Position in Layout */}
            {onMove && (
              <div className="flex items-center rounded-md border bg-background text-muted-foreground">
                <button
                  type="button"
                  onClick={() => onMove("left")}
                  className="px-1 py-0.5 hover:bg-muted rounded-l cursor-pointer transition-colors"
                  title={isDe ? "Nach links verschieben" : "Move left"}
                >
                  <ArrowLeft size={10} />
                </button>
                <button
                  type="button"
                  onClick={() => onMove("right")}
                  className="px-1 py-0.5 hover:bg-muted rounded-r cursor-pointer transition-colors"
                  title={isDe ? "Nach rechts verschieben" : "Move right"}
                >
                  <ArrowRight size={10} />
                </button>
              </div>
            )}

            {/* Width Stepper */}
            <div className="flex items-center rounded-md border bg-background text-muted-foreground">
              <button
                type="button"
                onClick={() => handleStepCol(-1)}
                disabled={activeColSpan <= minSpan}
                className="px-1 py-0.5 hover:bg-muted disabled:opacity-30 rounded-l cursor-pointer transition-colors"
                title={isDe ? "Breite -1" : "Width -1"}
              >
                <ChevronLeft size={10} />
              </button>
              <span className="px-1 font-mono text-[9px] font-bold text-foreground tabular-nums">
                {activeColSpan}/12
              </span>
              <button
                type="button"
                onClick={() => handleStepCol(1)}
                disabled={activeColSpan >= 12}
                className="px-1 py-0.5 hover:bg-muted disabled:opacity-30 rounded-r cursor-pointer transition-colors"
                title={isDe ? "Breite +1" : "Width +1"}
              >
                <ChevronRight size={10} />
              </button>
            </div>

            {/* Height Stepper */}
            <div className="flex items-center rounded-md border bg-background text-muted-foreground">
              <button
                type="button"
                onClick={() => handleStepRow(-1)}
                disabled={activeRowSpan <= minRow}
                className="px-1 py-0.5 hover:bg-muted disabled:opacity-30 rounded-l cursor-pointer transition-colors"
                title={isDe ? "Höhe -1" : "Height -1"}
              >
                <ChevronDown size={10} />
              </button>
              <span className="px-1 font-mono text-[9px] font-bold text-foreground tabular-nums">
                H:{activeRowSpan}
              </span>
              <button
                type="button"
                onClick={() => handleStepRow(1)}
                disabled={activeRowSpan >= maxRow}
                className="px-1 py-0.5 hover:bg-muted disabled:opacity-30 rounded-r cursor-pointer transition-colors"
                title={isDe ? "Höhe +1" : "Height +1"}
              >
                <ChevronUp size={10} />
              </button>
            </div>

            {/* Maximize / Minimize toggle */}
            <button
              type="button"
              onClick={handleToggleWidth}
              className="rounded-md p-1 text-muted-foreground hover:bg-muted hover:text-foreground transition cursor-pointer"
              title={
                activeColSpan >= 12
                  ? isDe ? "Standardbreite" : "Restore width"
                  : isDe ? "Volle Breite" : "Full width"
              }
            >
              {activeColSpan >= 12 ? <Minimize2 size={11} /> : <Maximize2 size={11} />}
            </button>

            {/* Remove widget */}
            <button
              type="button"
              onClick={onRemove}
              className="rounded-md p-1 text-destructive hover:bg-destructive/10 transition cursor-pointer"
              title={isDe ? "Widget entfernen" : "Remove widget"}
            >
              <Trash2 size={11} />
            </button>
          </div>
        </div>
      )}

      {/* Actual Inner Widget Content */}
      <div className="h-full w-full min-w-0 flex-1 flex flex-col overflow-hidden rounded-3xl">{children}</div>

      {/* Interactive Bottom-Right Corner Drag-to-Resize Handle (2D Resizing: Width & Height) */}
      {isEditMode && (
        <div
          onPointerDown={handleResizePointerDown("both")}
          title={isDe ? "Ziehen, um Breite und Höhe anzupassen" : "Drag to resize width and height"}
          className={cn(
            "absolute -right-1 -bottom-1 z-30 flex size-6 items-center justify-center rounded-br-2xl rounded-tl-lg bg-primary text-primary-foreground shadow-md cursor-se-resize select-none transition-transform hover:scale-115 active:scale-125",
            isResizing && "ring-4 ring-primary/30 scale-125 bg-primary",
          )}
        >
          {/* Diagonal grip dots */}
          <svg viewBox="0 0 6 6" className="size-3 fill-current opacity-90">
            <circle cx="5" cy="5" r="0.8" />
            <circle cx="5" cy="3" r="0.8" />
            <circle cx="3" cy="5" r="0.8" />
            <circle cx="5" cy="1" r="0.8" />
            <circle cx="3" cy="3" r="0.8" />
            <circle cx="1" cy="5" r="0.8" />
          </svg>
        </div>
      )}

      {/* Interactive Right Edge Drag-to-Resize Bar (Width) */}
      {isEditMode && (
        <div
          onPointerDown={handleResizePointerDown("width")}
          title={isDe ? "Breite ziehen" : "Drag width"}
          className="absolute top-4 bottom-6 -right-1 z-20 w-2 cursor-ew-resize hover:bg-primary/50 transition-colors rounded-full"
        />
      )}

      {/* Interactive Bottom Edge Drag-to-Resize Bar (Height / Row Span) */}
      {isEditMode && (
        <div
          onPointerDown={handleResizePointerDown("height")}
          title={isDe ? "Höhe ziehen" : "Drag height"}
          className="absolute -bottom-1 left-4 right-7 z-20 h-2 cursor-ns-resize hover:bg-primary/50 transition-colors rounded-full"
        />
      )}
    </div>
  );
}
