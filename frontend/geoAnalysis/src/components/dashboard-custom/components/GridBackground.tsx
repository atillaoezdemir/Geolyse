"use client";

import React from "react";
import { GridMath12Col, rowToPxY, rowSpanToPxHeight } from "../hooks/useDashboardLayoutEngine";

interface GridBackgroundProps {
  gridMath: GridMath12Col;
  totalRows?: number;
}

export function GridBackground({
  gridMath,
  totalRows = 8,
}: GridBackgroundProps) {
  const safeRows = Math.max(6, totalRows);

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none absolute inset-0 z-0 rounded-3xl border-2 border-dashed border-primary/20 bg-primary/[0.012] overflow-hidden select-none"
    >
      {/* 12 Vertical Columns */}
      <div
        style={{
          paddingLeft: `${gridMath.padding}px`,
          paddingRight: `${gridMath.padding}px`,
          columnGap: `${gridMath.colGap}px`,
        }}
        className="absolute inset-0 grid grid-cols-12 pointer-events-none"
      >
        {Array.from({ length: 12 }).map((_, col) => (
          <div
            key={`grid-col-${col}`}
            className="flex h-full flex-col justify-between border-x border-dashed border-primary/15 bg-primary/[0.006] py-3 text-center text-[10px] font-mono font-bold text-primary/30"
          >
            <span>C{col + 1}</span>
            <span>C{col + 1}</span>
          </div>
        ))}
      </div>

      {/* Horizontal Row Guide Lines */}
      {Array.from({ length: safeRows }).map((_, row) => (
        <div
          key={`grid-row-guide-${row}`}
          style={{
            top: `${rowToPxY(row)}px`,
            height: `${rowSpanToPxHeight(1)}px`,
          }}
          className="absolute left-0 right-0 border-y border-dashed border-primary/10 pointer-events-none flex items-center justify-end px-3 text-[9px] font-mono font-medium text-primary/25"
        >
          <span>Row {row + 1}</span>
        </div>
      ))}
    </div>
  );
}
