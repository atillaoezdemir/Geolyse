"use client";

import React, { createContext, useContext, useId, useState } from "react";
import { ChevronDown } from "lucide-react";
import { cn } from "@/lib/utils";

type AccordionType = "single" | "multiple";

interface AccordionContextValue {
  type: AccordionType;
  openValues: Set<string>;
  toggle: (value: string) => void;
}

const AccordionContext = createContext<AccordionContextValue | null>(null);

function useAccordionContext() {
  const context = useContext(AccordionContext);
  if (!context) {
    throw new Error("Accordion components must be wrapped in <Accordion>");
  }
  return context;
}

export interface AccordionProps {
  type?: AccordionType;
  defaultValue?: string | string[];
  value?: string | string[];
  onValueChange?: (value: string | string[]) => void;
  children: React.ReactNode;
  className?: string;
}

export function Accordion({
  type = "single",
  defaultValue,
  value: controlledValue,
  onValueChange,
  children,
  className,
}: AccordionProps) {
  const [internalOpen, setInternalOpen] = useState<Set<string>>(() => {
    if (defaultValue) {
      return new Set(Array.isArray(defaultValue) ? defaultValue : [defaultValue]);
    }
    return new Set();
  });

  const isControlled = controlledValue !== undefined;
  const currentOpen = isControlled
    ? new Set(Array.isArray(controlledValue) ? controlledValue : [controlledValue])
    : internalOpen;

  const toggle = (itemValue: string) => {
    let next: Set<string>;
    if (type === "single") {
      next = currentOpen.has(itemValue) ? new Set() : new Set([itemValue]);
    } else {
      next = new Set(currentOpen);
      if (next.has(itemValue)) {
        next.delete(itemValue);
      } else {
        next.add(itemValue);
      }
    }

    if (!isControlled) {
      setInternalOpen(next);
    }

    if (onValueChange) {
      const result = type === "single" ? Array.from(next)[0] || "" : Array.from(next);
      onValueChange(result);
    }
  };

  return (
    <AccordionContext.Provider value={{ type, openValues: currentOpen, toggle }}>
      <div className={cn("divide-y divide-border/60", className)}>{children}</div>
    </AccordionContext.Provider>
  );
}

export interface AccordionItemProps {
  value: string;
  children: React.ReactNode;
  className?: string;
}

export function AccordionItem({ value, children, className }: AccordionItemProps) {
  return (
    <div
      data-accordion-item={value}
      className={cn(
        "group border-b border-border/60 transition-colors last:border-b-0",
        className,
      )}
    >
      {children}
    </div>
  );
}

export interface AccordionTriggerProps {
  value: string;
  children: React.ReactNode;
  badge?: React.ReactNode;
  className?: string;
}

export function AccordionTrigger({
  value,
  children,
  badge,
  className,
}: AccordionTriggerProps) {
  const { openValues, toggle } = useAccordionContext();
  const isOpen = openValues.has(value);
  const triggerId = useId();
  const contentId = useId();

  return (
    <h3 className="m-0 p-0 text-base font-medium">
      <button
        type="button"
        id={triggerId}
        aria-controls={contentId}
        aria-expanded={isOpen}
        onClick={() => toggle(value)}
        className={cn(
          "flex w-full cursor-pointer items-center justify-between gap-4 py-4 text-left font-semibold transition-all hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary focus-visible:ring-offset-2",
          isOpen ? "text-primary" : "text-foreground",
          className,
        )}
      >
        <span className="flex min-w-0 flex-1 items-center gap-2.5">
          {badge}
          <span className="truncate text-sm sm:text-base leading-snug">{children}</span>
        </span>
        <ChevronDown
          size={18}
          className={cn(
            "shrink-0 text-muted-foreground transition-transform duration-200",
            isOpen && "rotate-180 text-primary",
          )}
        />
      </button>
    </h3>
  );
}

export interface AccordionContentProps {
  value: string;
  children: React.ReactNode;
  className?: string;
}

export function AccordionContent({
  value,
  children,
  className,
}: AccordionContentProps) {
  const { openValues } = useAccordionContext();
  const isOpen = openValues.has(value);

  if (!isOpen) return null;

  return (
    <div
      role="region"
      className={cn(
        "pb-4 text-sm leading-relaxed text-muted-foreground animate-in fade-in-0 slide-in-from-top-1 duration-200",
        className,
      )}
    >
      {children}
    </div>
  );
}
