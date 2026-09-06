"use client";

import React, { useState, useEffect, useCallback, useMemo, useRef } from "react";
import { DashboardScope, UserWidgetItem, WidgetDefinition } from "../types";
import { DEFAULT_LAYOUTS } from "../registry/defaultLayouts";
import { UNIFIED_WIDGET_CATALOG } from "../registry/widgetCatalog";

export const TOTAL_COLUMNS = 12;
export const COLUMN_GAP = 16;
export const CANVAS_PADDING = 16;
export const BLOCK_HEIGHT = 130;
export const BLOCK_GAP = 16;
export const CANVAS_TOP_OFFSET = 16;
// Keep a generous common ceiling for the canvas while allowing every widget to
// grow naturally. Individual catalog entries can still opt into a stricter
// limit when a component has a genuine technical constraint.
export const MAX_ROW_SPAN = 12;

export interface GridMath12Col {
  usableWidth: number;
  oneColWidth: number;
  colGap: number;
  padding: number;
}

export function get12ColGridMath(containerWidth: number): GridMath12Col {
  const padding = CANVAS_PADDING;
  const colGap = COLUMN_GAP;
  const usableWidth = Math.max(320, containerWidth - 2 * padding);
  const totalGaps = (TOTAL_COLUMNS - 1) * colGap;

  // Floor column width to force exact integer pixels
  const rawColWidth = Math.floor((usableWidth - totalGaps) / TOTAL_COLUMNS);
  const oneColWidth = Math.max(20, rawColWidth);

  // Total exact pixel width occupied by 12 columns and 11 gaps
  const actualGridWidth = TOTAL_COLUMNS * oneColWidth + totalGaps;

  // Distribute leftover pixel remainder evenly between left and right side padding
  const extraPadding = Math.floor((usableWidth - actualGridWidth) / 2);
  const sidePadding = padding + extraPadding;

  return { usableWidth, oneColWidth, colGap, padding: sidePadding };
}

export function colToPxX(col: number, gridMath: GridMath12Col): number {
  const safeCol = isNaN(col) ? 0 : Math.max(0, Math.min(TOTAL_COLUMNS - 1, col));
  return gridMath.padding + safeCol * (gridMath.oneColWidth + gridMath.colGap);
}

export function colSpanToPxWidth(colSpan: number, gridMath: GridMath12Col): number {
  const safeSpan = isNaN(colSpan) ? 1 : Math.max(1, Math.min(TOTAL_COLUMNS, colSpan));
  return safeSpan * gridMath.oneColWidth + (safeSpan - 1) * gridMath.colGap;
}

export function pxXToCol(pxX: number, gridMath: GridMath12Col, colSpan: number = 1): number {
  if (isNaN(pxX)) return 0;
  const colDenom = gridMath.oneColWidth + gridMath.colGap;
  if (!colDenom || isNaN(colDenom)) return 0;
  const colFloat = (pxX - gridMath.padding) / colDenom;
  const col = Math.round(colFloat);
  if (isNaN(col)) return 0;
  const safeSpan = isNaN(colSpan) ? 1 : colSpan;
  return Math.max(0, Math.min(TOTAL_COLUMNS - safeSpan, col));
}

export function pxWidthToColSpan(pxWidth: number, gridMath: GridMath12Col): number {
  if (!pxWidth || isNaN(pxWidth)) return 1;
  const colDenom = gridMath.oneColWidth + gridMath.colGap;
  if (!colDenom || isNaN(colDenom)) return 1;
  const colSpanFloat = (pxWidth + gridMath.colGap) / colDenom;
  const colSpan = Math.round(colSpanFloat);
  if (isNaN(colSpan)) return 1;
  return Math.max(1, Math.min(TOTAL_COLUMNS, colSpan));
}

// ── Discrete 2D Row Block Functions ──
export function rowToPxY(row: number): number {
  const safeRow = isNaN(row) ? 0 : Math.max(0, row);
  return CANVAS_TOP_OFFSET + safeRow * (BLOCK_HEIGHT + BLOCK_GAP);
}

export function rowSpanToPxHeight(rowSpan: number): number {
  const safeSpan = isNaN(rowSpan) ? 1 : Math.max(1, rowSpan);
  return safeSpan * BLOCK_HEIGHT + (safeSpan - 1) * BLOCK_GAP;
}

export function pxYToRow(pxY: number): number {
  if (isNaN(pxY)) return 0;
  const rowDenom = BLOCK_HEIGHT + BLOCK_GAP;
  const rowFloat = (pxY - CANVAS_TOP_OFFSET) / rowDenom;
  const row = Math.round(rowFloat);
  return isNaN(row) ? 0 : Math.max(0, row);
}

export function pxHeightToRowSpan(pxHeight: number): number {
  if (!pxHeight || isNaN(pxHeight)) return 1;
  const rowDenom = BLOCK_HEIGHT + BLOCK_GAP;
  const rowSpanFloat = (pxHeight + BLOCK_GAP) / rowDenom;
  const rowSpan = Math.round(rowSpanFloat);
  if (isNaN(rowSpan)) return 1;
  return Math.max(1, Math.min(MAX_ROW_SPAN, rowSpan));
}

export type GridRect = {
  col: number;
  row: number;
  colSpan: number;
  rowSpan: number;
};

export function isGridOverlapping(a: GridRect, b: GridRect): boolean {
  return !(
    a.col + a.colSpan <= b.col ||
    b.col + b.colSpan <= a.col ||
    a.row + a.rowSpan <= b.row ||
    b.row + b.rowSpan <= a.row
  );
}

export function toGridRect(item: UserWidgetItem, gridMath: GridMath12Col): GridRect {
  const colSpan = Math.max(
    1,
    Math.min(TOTAL_COLUMNS, item.colSpan || (item.widthPx ? pxWidthToColSpan(item.widthPx, gridMath) : 6)),
  );
  const rowSpan = Math.max(
    1,
    Math.min(MAX_ROW_SPAN, item.rowSpan || (item.heightPx ? pxHeightToRowSpan(item.heightPx) : 2)),
  );
  const col = Math.max(
    0,
    Math.min(TOTAL_COLUMNS - colSpan, item.col !== undefined ? item.col : (item.x !== undefined ? pxXToCol(item.x, gridMath, colSpan) : 0)),
  );
  const row = item.row !== undefined ? item.row : (item.y !== undefined ? pxYToRow(item.y) : 0);

  return { col, row, colSpan, rowSpan };
}

export function canOccupyGridSlot(
  candidate: GridRect,
  placedWidgets: UserWidgetItem[],
  gridMath: GridMath12Col,
): boolean {
  return placedWidgets.every((placed) => !isGridOverlapping(candidate, toGridRect(placed, gridMath)));
}

export function findNextOpenGridSlot(
  startCol: number,
  startRow: number,
  colSpan: number,
  rowSpan: number,
  placedWidgets: UserWidgetItem[],
  gridMath: GridMath12Col,
): { col: number; row: number } {
  const maxCol = Math.max(0, TOTAL_COLUMNS - colSpan);
  const safeStartCol = Math.max(0, Math.min(maxCol, startCol));
  const safeStartRow = Math.max(0, startRow);
  const lowestOpenRow = placedWidgets.reduce((maxRow, item) => {
    const rect = toGridRect(item, gridMath);
    return Math.max(maxRow, rect.row + rect.rowSpan + 1);
  }, safeStartRow + 20);

  for (let row = safeStartRow; row <= lowestOpenRow; row += 1) {
    const firstCol = row === safeStartRow ? safeStartCol : 0;
    for (let col = firstCol; col <= maxCol; col += 1) {
      if (canOccupyGridSlot({ col, row, colSpan, rowSpan }, placedWidgets, gridMath)) {
        return { col, row };
      }
    }
  }

  return { col: 0, row: lowestOpenRow + 1 };
}

export function findFirstOpenGridSlot(
  colSpan: number,
  rowSpan: number,
  placedWidgets: UserWidgetItem[],
  gridMath: GridMath12Col,
): { col: number; row: number } {
  return findNextOpenGridSlot(0, 0, colSpan, rowSpan, placedWidgets, gridMath);
}

/**
 * 2D Block-by-Block Dynamic Reflow Engine
 */
export function calculateDynamicReflowLayout(
  targetInstanceId: string,
  candidateCol: number,
  candidateRow: number,
  allWidgets: UserWidgetItem[],
  containerWidth: number,
  customColSpan?: number,
  customRowSpan?: number,
): UserWidgetItem[] {
  const gridMath = get12ColGridMath(containerWidth);
  const currentItem = allWidgets.find((w) => w.instanceId === targetInstanceId);
  if (!currentItem) return allWidgets;

  const colSpan = Math.max(
    1,
    Math.min(
      TOTAL_COLUMNS,
      customColSpan || currentItem.colSpan || (currentItem.widthPx ? pxWidthToColSpan(currentItem.widthPx, gridMath) : 6),
    ),
  );
  const rowSpan = Math.max(
    1,
    Math.min(
      MAX_ROW_SPAN,
      customRowSpan || currentItem.rowSpan || (currentItem.heightPx ? pxHeightToRowSpan(currentItem.heightPx) : 2),
    ),
  );

  const safeCol = Math.max(0, Math.min(TOTAL_COLUMNS - colSpan, candidateCol));
  const safeRow = Math.max(0, candidateRow);

  const widthPx = colSpanToPxWidth(colSpan, gridMath);
  const heightPx = rowSpanToPxHeight(rowSpan);

  const clampedX = colToPxX(safeCol, gridMath);
  const clampedY = rowToPxY(safeRow);

  const placedCard: UserWidgetItem = {
    ...currentItem,
    col: safeCol,
    row: safeRow,
    colSpan,
    rowSpan,
    x: clampedX,
    y: clampedY,
    widthPx,
    heightPx,
  };

  const otherWidgets = allWidgets.filter((w) => w.instanceId !== targetInstanceId);
  const sortedOthers = [...otherWidgets].sort(
    (a, b) => (a.row ?? 0) - (b.row ?? 0) || (a.col ?? 0) - (b.col ?? 0),
  );
  const cleanResult: UserWidgetItem[] = [placedCard];

  for (const item of sortedOthers) {
    const rect = toGridRect(item, gridMath);
    const nextSlot = canOccupyGridSlot(rect, cleanResult, gridMath)
      ? { col: rect.col, row: rect.row }
      : findNextOpenGridSlot(rect.col, rect.row, rect.colSpan, rect.rowSpan, cleanResult, gridMath);

    cleanResult.push({
      ...item,
      col: nextSlot.col,
      row: nextSlot.row,
      colSpan: rect.colSpan,
      rowSpan: rect.rowSpan,
      x: colToPxX(nextSlot.col, gridMath),
      y: rowToPxY(nextSlot.row),
      widthPx: colSpanToPxWidth(rect.colSpan, gridMath),
      heightPx: rowSpanToPxHeight(rect.rowSpan),
    });
  }

  // Final sort and order update
  return cleanResult
    .sort((a, b) => (a.row ?? 0) - (b.row ?? 0) || (a.col ?? 0) - (b.col ?? 0))
    .map((w, idx) => ({ ...w, order: idx }));
}

export function sanitizeWidgetLayout(
  rawLayout: unknown,
  fallbackLayout: UserWidgetItem[],
  catalog: WidgetDefinition[],
  containerWidth: number,
): UserWidgetItem[] {
  const defMap = new Map(catalog.map((d) => [d.id, d]));
  const sourceLayout = Array.isArray(rawLayout) && rawLayout.length > 0 ? rawLayout : fallbackLayout;
  const gridMath = get12ColGridMath(containerWidth);

  const sanitized = sourceLayout.reduce<UserWidgetItem[]>((result, rawItem, index) => {
    if (!rawItem || typeof rawItem !== "object") return result;
    const item = rawItem as Partial<UserWidgetItem>;
    if (!item.widgetId || !defMap.has(item.widgetId)) return result;

    const def = defMap.get(item.widgetId);
    const minColSpan = def?.minColSpan ?? 1;
    const minRowSpan = def?.minRowSpan ?? 1;
    const defaultCol = def?.defaultColSpan ?? 6;
    const defaultRow = def?.defaultRowSpan ?? 2;

    const colSpan = Math.max(minColSpan, Math.min(TOTAL_COLUMNS, item.colSpan ?? defaultCol));
    const maxRowSpan = def?.maxRowSpan ?? MAX_ROW_SPAN;
    const rowSpan = Math.max(minRowSpan, Math.min(maxRowSpan, item.rowSpan ?? defaultRow));

    const col = Math.max(0, Math.min(TOTAL_COLUMNS - colSpan, item.col ?? 0));
    const row = Math.max(0, item.row ?? index);

    const instanceId =
      typeof item.instanceId === "string" && item.instanceId.trim()
        ? item.instanceId
        : `widget-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`;

    result.push({
      instanceId,
      widgetId: item.widgetId,
      col,
      row,
      colSpan,
      rowSpan,
      x: colToPxX(col, gridMath),
      y: rowToPxY(row),
      widthPx: colSpanToPxWidth(colSpan, gridMath),
      heightPx: rowSpanToPxHeight(rowSpan),
      order: item.order ?? index,
    });

    return result;
  }, []);

  return sanitized
    .sort((a, b) => (a.row ?? 0) - (b.row ?? 0) || (a.col ?? 0) - (b.col ?? 0))
    .map((item, idx) => ({ ...item, order: idx }));
}

export interface ActiveDragSession {
  instanceId: string;
  widgetId: string;
  mouseStartX: number;
  mouseStartY: number;
  itemStartX: number;
  itemStartY: number;
  dragX: number;
  dragY: number;
  previewCol: number;
  previewRow: number;
  previewColSpan: number;
  previewRowSpan: number;
  previewX: number;
  previewY: number;
  widthPx: number;
  heightPx: number;
  title: string;
}

export function useDashboardLayoutEngine(
  scope: DashboardScope,
  scopeId: string = "default",
  containerRef?: React.RefObject<HTMLDivElement | null>,
  layoutPreset?: UserWidgetItem[],
) {
  // A layout version makes deliberate default-layout improvements take effect once.
  const storageKey = `geolyse_layout_${scope}_${scopeId}${scope === "benchmark" ? "_v6" : ""}`;
  const defaultLayout: UserWidgetItem[] = useMemo(
    () => (layoutPreset?.length ? layoutPreset : DEFAULT_LAYOUTS[scope] || []),
    [layoutPreset, scope],
  );
  const availableWidgets = useMemo(
    () => UNIFIED_WIDGET_CATALOG.filter((w) => w.scope === scope || w.scope === "all"),
    [scope],
  );

  const [containerWidth, setContainerWidth] = useState<number>(1200);
  const [activeDrag, setActiveDrag] = useState<ActiveDragSession | null>(null);
  const [livePreviewWidgets, setLivePreviewWidgets] = useState<UserWidgetItem[] | null>(null);
  const [isEditMode, setIsEditMode] = useState(false);
  const [isMounted, setIsMounted] = useState(false);
  const dragCleanupRef = useRef<(() => void) | null>(null);

  // Initialize and load layout
  const [widgets, setWidgets] = useState<UserWidgetItem[]>(() => {
    try {
      if (typeof window !== "undefined") {
        const stored = localStorage.getItem(storageKey);
        if (stored) {
          const parsed = JSON.parse(stored);
          if (Array.isArray(parsed) && parsed.length > 0) {
            return sanitizeWidgetLayout(parsed, defaultLayout, availableWidgets, 1200);
          }
        }
      }
    } catch (e) {
      console.error("Failed to load dashboard layout:", e);
    }
    return sanitizeWidgetLayout(defaultLayout, defaultLayout, availableWidgets, 1200);
  });

  // Client mount
  useEffect(() => {
    setIsMounted(true);
  }, []);

  // ResizeObserver on container
  useEffect(() => {
    const updateWidth = () => {
      if (containerRef?.current) {
        const newWidth = containerRef.current.clientWidth;
        if (newWidth > 100) {
          setContainerWidth(newWidth);
        }
      }
    };

    updateWidth();
    const observedElement = containerRef?.current;
    const resizeObserver =
      typeof ResizeObserver !== "undefined" && observedElement
        ? new ResizeObserver(updateWidth)
        : null;

    if (resizeObserver && observedElement) {
      resizeObserver.observe(observedElement);
    }

    window.addEventListener("resize", updateWidth);
    return () => {
      resizeObserver?.disconnect();
      window.removeEventListener("resize", updateWidth);
    };
  }, [containerRef]);

  // Recalculate pixel coordinates whenever containerWidth changes
  useEffect(() => {
    if (!containerWidth) return;
    const gridMath = get12ColGridMath(containerWidth);

    setWidgets((prevWidgets) => {
      let changed = false;
      const updated = prevWidgets.map((w) => {
        const colSpan = w.colSpan || 6;
        const rowSpan = w.rowSpan || 2;
        const col = Math.max(0, Math.min(TOTAL_COLUMNS - colSpan, w.col ?? 0));
        const row = Math.max(0, w.row ?? 0);

        const expectedX = colToPxX(col, gridMath);
        const expectedY = rowToPxY(row);
        const expectedW = colSpanToPxWidth(colSpan, gridMath);
        const expectedH = rowSpanToPxHeight(rowSpan);

        if (
          w.x !== expectedX ||
          w.y !== expectedY ||
          w.widthPx !== expectedW ||
          w.heightPx !== expectedH
        ) {
          changed = true;
          return {
            ...w,
            col,
            row,
            colSpan,
            rowSpan,
            x: expectedX,
            y: expectedY,
            widthPx: expectedW,
            heightPx: expectedH,
          };
        }
        return w;
      });

      return changed ? updated : prevWidgets;
    });
  }, [containerWidth]);

  // Persist layout to localStorage
  const saveLayout = useCallback(
    (newWidgets: UserWidgetItem[]) => {
      setWidgets(newWidgets);
      if (typeof window !== "undefined") {
        try {
          localStorage.setItem(storageKey, JSON.stringify(newWidgets));
        } catch (e) {
          console.error("Failed to save custom dashboard layout:", e);
        }
      }
    },
    [storageKey],
  );

  // Start 2D mouse drag
  const startDragCard = useCallback(
    (e: React.MouseEvent | React.PointerEvent, instanceId: string) => {
      if (!isEditMode) return;
      e.preventDefault();
      e.stopPropagation();
      dragCleanupRef.current?.();
      dragCleanupRef.current = null;

      const targetItem = widgets.find((w) => w.instanceId === instanceId);
      if (!targetItem) return;

      const gridMath = get12ColGridMath(containerWidth);
      const containerRect = containerRef?.current?.getBoundingClientRect();
      const containerTop = (containerRect ? containerRect.top : 0) + window.scrollY;
      const containerLeft = (containerRect ? containerRect.left : 0) + window.scrollX;

      const initialMouseDocX = e.clientX + window.scrollX;
      const initialMouseDocY = e.clientY + window.scrollY;

      const itemCurrentX = targetItem.x ?? colToPxX(targetItem.col ?? 0, gridMath);
      const itemCurrentY = targetItem.y ?? rowToPxY(targetItem.row ?? 0);

      const mouseOffsetX = initialMouseDocX - (containerLeft + itemCurrentX);
      const mouseOffsetY = initialMouseDocY - (containerTop + itemCurrentY);

      document.body.style.userSelect = "none";
      document.body.style.cursor = "grabbing";

      const colSpan = targetItem.colSpan || 6;
      const rowSpan = targetItem.rowSpan || 2;
      const startCol = targetItem.col ?? 0;
      const startRow = targetItem.row ?? 0;

      const def = availableWidgets.find((w) => w.id === targetItem.widgetId);
      const title = def?.title || targetItem.widgetId;

      const initialSession: ActiveDragSession = {
        instanceId,
        widgetId: targetItem.widgetId,
        mouseStartX: e.clientX,
        mouseStartY: e.clientY,
        itemStartX: itemCurrentX,
        itemStartY: itemCurrentY,
        dragX: itemCurrentX,
        dragY: itemCurrentY,
        previewCol: startCol,
        previewRow: startRow,
        previewColSpan: colSpan,
        previewRowSpan: rowSpan,
        previewX: itemCurrentX,
        previewY: itemCurrentY,
        widthPx: colSpanToPxWidth(colSpan, gridMath),
        heightPx: rowSpanToPxHeight(rowSpan),
        title,
      };

      setActiveDrag(initialSession);

      const onMouseMove = (moveEvent: MouseEvent) => {
        moveEvent.preventDefault();

        const currentMouseDocX = moveEvent.clientX + window.scrollX;
        const currentMouseDocY = moveEvent.clientY + window.scrollY;

        const currentContainerRect = containerRef?.current?.getBoundingClientRect();
        const liveContainerTop = (currentContainerRect ? currentContainerRect.top : 0) + window.scrollY;
        const liveContainerLeft = (currentContainerRect ? currentContainerRect.left : 0) + window.scrollX;

        const rawDragX = Math.round(currentMouseDocX - liveContainerLeft - mouseOffsetX);
        const rawDragY = Math.round(currentMouseDocY - liveContainerTop - mouseOffsetY);

        const candidateCol = pxXToCol(rawDragX, gridMath, colSpan);
        const candidateRow = pxYToRow(rawDragY);

        const reflowed = calculateDynamicReflowLayout(
          instanceId,
          candidateCol,
          candidateRow,
          widgets,
          containerWidth,
          colSpan,
          rowSpan,
        );

        const targetReflowed = reflowed.find((w) => w.instanceId === instanceId);
        const targetCol = targetReflowed?.col ?? candidateCol;
        const targetRow = targetReflowed?.row ?? candidateRow;

        const targetX = colToPxX(targetCol, gridMath);
        const targetY = rowToPxY(targetRow);

        setActiveDrag((prev) =>
          prev
            ? {
                ...prev,
                dragX: rawDragX,
                dragY: rawDragY,
                previewCol: targetCol,
                previewRow: targetRow,
                previewColSpan: colSpan,
                previewRowSpan: rowSpan,
                previewX: targetX,
                previewY: targetY,
              }
            : null,
        );

        setLivePreviewWidgets(reflowed);
      };

      const onMouseUp = (upEvent: MouseEvent) => {
        upEvent.preventDefault();
        dragCleanupRef.current?.();
        dragCleanupRef.current = null;

        setLivePreviewWidgets((reflowedPreview) => {
          if (reflowedPreview) {
            saveLayout(reflowedPreview);
          }
          return null;
        });

        setActiveDrag(null);
      };

      const cleanupDragListeners = () => {
        document.body.style.userSelect = "";
        document.body.style.cursor = "";
        window.removeEventListener("mousemove", onMouseMove);
        window.removeEventListener("mouseup", onMouseUp);
      };

      window.addEventListener("mousemove", onMouseMove, { passive: false });
      window.addEventListener("mouseup", onMouseUp, { passive: false });
      dragCleanupRef.current = cleanupDragListeners;
    },
    [isEditMode, widgets, containerWidth, containerRef, availableWidgets, saveLayout],
  );

  useEffect(() => {
    return () => {
      dragCleanupRef.current?.();
      dragCleanupRef.current = null;
    };
  }, []);

  const addWidget = useCallback(
    (def: WidgetDefinition) => {
      const gridMath = get12ColGridMath(containerWidth);
      const colSpan = def.defaultColSpan || 6;
      const rowSpan = def.defaultRowSpan || 2;

      const targetSlot = findFirstOpenGridSlot(colSpan, rowSpan, widgets, gridMath);
      const newInstance: UserWidgetItem = {
        instanceId: `${def.id}-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
        widgetId: def.id,
        col: targetSlot.col,
        row: targetSlot.row,
        colSpan,
        rowSpan,
        x: colToPxX(targetSlot.col, gridMath),
        y: rowToPxY(targetSlot.row),
        widthPx: colSpanToPxWidth(colSpan, gridMath),
        heightPx: rowSpanToPxHeight(rowSpan),
        order: widgets.length,
      };

      const reflowed = calculateDynamicReflowLayout(
        newInstance.instanceId,
        targetSlot.col,
        targetSlot.row,
        [...widgets, newInstance],
        containerWidth,
        colSpan,
        rowSpan,
      );

      saveLayout(reflowed);
      return newInstance.instanceId;
    },
    [widgets, containerWidth, saveLayout],
  );

  const removeWidget = useCallback(
    (instanceId: string) => {
      saveLayout(widgets.filter((w) => w.instanceId !== instanceId));
    },
    [widgets, saveLayout],
  );

  const customResize2DBlocks = useCallback(
    (instanceId: string, targetColSpan: number, targetRowSpan: number) => {
      const targetItem = widgets.find((w) => w.instanceId === instanceId);
      if (!targetItem) return;

      const def = availableWidgets.find((w) => w.id === targetItem.widgetId);
      const minColSpan = def?.minColSpan || 1;
      const minRowSpan = def?.minRowSpan || 1;
      const maxRowSpan = def?.maxRowSpan || MAX_ROW_SPAN;

      const safeColSpan = Math.max(minColSpan, Math.min(TOTAL_COLUMNS, targetColSpan));
      const safeRowSpan = Math.max(minRowSpan, Math.min(maxRowSpan, targetRowSpan));

      const safeCol = Math.min(TOTAL_COLUMNS - safeColSpan, targetItem.col ?? 0);
      const safeRow = targetItem.row ?? 0;

      const reflowed = calculateDynamicReflowLayout(
        instanceId,
        safeCol,
        safeRow,
        widgets,
        containerWidth,
        safeColSpan,
        safeRowSpan,
      );

      saveLayout(reflowed);
    },
    [widgets, availableWidgets, containerWidth, saveLayout],
  );

  const updateWidget = useCallback(
    (instanceId: string, updates: Partial<UserWidgetItem>) => {
      const targetItem = widgets.find((w) => w.instanceId === instanceId);
      if (!targetItem) return;

      const colSpan = updates.colSpan ?? targetItem.colSpan;
      const rowSpan = updates.rowSpan ?? targetItem.rowSpan;
      const col = updates.col ?? targetItem.col ?? 0;
      const row = updates.row ?? targetItem.row ?? 0;

      const reflowed = calculateDynamicReflowLayout(
        instanceId,
        col,
        row,
        widgets,
        containerWidth,
        colSpan,
        rowSpan,
      );

      saveLayout(reflowed);
    },
    [widgets, containerWidth, saveLayout],
  );

  const moveWidgetOrder = useCallback(
    (sourceInstanceId: string, direction: "up" | "down" | "left" | "right") => {
      const target = widgets.find((w) => w.instanceId === sourceInstanceId);
      if (!target) return;

      let newCol = target.col ?? 0;
      let newRow = target.row ?? 0;

      if (direction === "left") newCol = Math.max(0, newCol - 1);
      if (direction === "right") newCol = Math.min(TOTAL_COLUMNS - target.colSpan, newCol + 1);
      if (direction === "up") newRow = Math.max(0, newRow - 1);
      if (direction === "down") newRow = newRow + 1;

      const reflowed = calculateDynamicReflowLayout(
        sourceInstanceId,
        newCol,
        newRow,
        widgets,
        containerWidth,
        target.colSpan,
        target.rowSpan,
      );

      saveLayout(reflowed);
    },
    [widgets, containerWidth, saveLayout],
  );

  const reorderWidgets = useCallback(
    (
      sourceInstanceId: string,
      targetInstanceId: string,
      position: "before" | "after" | "swap" = "after",
    ) => {
      const source = widgets.find((w) => w.instanceId === sourceInstanceId);
      const target = widgets.find((w) => w.instanceId === targetInstanceId);
      if (!source || !target || sourceInstanceId === targetInstanceId) return;

      let nextSourceColSpan = source.colSpan;
      let candidateCol = target.col ?? 0;
      let candidateRow = target.row ?? 0;

      if (position === "after") {
        if (target.col + target.colSpan + source.colSpan <= TOTAL_COLUMNS) {
          candidateCol = target.col + target.colSpan;
          candidateRow = target.row;
        } else if (target.colSpan < TOTAL_COLUMNS) {
          const availableCols = TOTAL_COLUMNS - (target.col + target.colSpan);
          if (availableCols >= 3) {
            nextSourceColSpan = availableCols;
            candidateCol = target.col + target.colSpan;
            candidateRow = target.row;
          } else {
            candidateCol = 0;
            candidateRow = target.row + target.rowSpan;
          }
        } else {
          candidateCol = 0;
          candidateRow = target.row + target.rowSpan;
        }
      } else if (position === "before") {
        if (target.col >= source.colSpan) {
          candidateCol = target.col - source.colSpan;
          candidateRow = target.row;
        } else {
          candidateCol = 0;
          candidateRow = target.row;
        }
      }

      // Reorder items in array as well
      const reorderedList = [...widgets];
      const sIdx = reorderedList.findIndex((w) => w.instanceId === sourceInstanceId);
      const [moved] = reorderedList.splice(sIdx, 1);
      const tIdx = reorderedList.findIndex((w) => w.instanceId === targetInstanceId);
      const insertAt = position === "after" ? tIdx + 1 : tIdx;
      reorderedList.splice(insertAt, 0, moved);

      const reflowed = calculateDynamicReflowLayout(
        sourceInstanceId,
        candidateCol,
        candidateRow,
        reorderedList,
        containerWidth,
        nextSourceColSpan,
        source.rowSpan,
      );

      saveLayout(reflowed);
    },
    [widgets, containerWidth, saveLayout],
  );

  const moveWidgetToSlot = useCallback(
    (sourceInstanceId: string, targetCol: number, targetRow: number) => {
      const source = widgets.find((w) => w.instanceId === sourceInstanceId);
      if (!source) return;

      const safeCol = Math.max(0, Math.min(TOTAL_COLUMNS - source.colSpan, targetCol));
      const safeRow = Math.max(0, targetRow);

      const reflowed = calculateDynamicReflowLayout(
        sourceInstanceId,
        safeCol,
        safeRow,
        widgets,
        containerWidth,
        source.colSpan,
        source.rowSpan,
      );

      saveLayout(reflowed);
    },
    [widgets, containerWidth, saveLayout],
  );

  const resetToDefault = useCallback(() => {
    const sanitized = sanitizeWidgetLayout(defaultLayout, defaultLayout, availableWidgets, containerWidth);
    saveLayout(sanitized);
    setLivePreviewWidgets(null);
  }, [defaultLayout, availableWidgets, containerWidth, saveLayout]);

  const displayedWidgets = livePreviewWidgets || widgets;

  // Calculate total canvas height
  const gridMath = get12ColGridMath(containerWidth);
  const maxRow = displayedWidgets.reduce((max, w) => {
    const rect = toGridRect(w, gridMath);
    return Math.max(max, rect.row + rect.rowSpan);
  }, 4);
  const canvasHeight = Math.max(500, rowToPxY(maxRow) + 80);

  return {
    widgets: displayedWidgets,
    activeDrag,
    isMounted,
    isEditMode,
    setIsEditMode,
    containerWidth,
    canvasHeight,
    gridMath,
    maxRow,
    startDragCard,
    addWidget,
    removeWidget,
    updateWidget,
    customResize2DBlocks,
    moveWidgetOrder,
    reorderWidgets,
    moveWidgetToSlot,
    resetToDefault,
    availableWidgets,
  };
}
