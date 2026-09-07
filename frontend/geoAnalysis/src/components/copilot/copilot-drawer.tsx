"use client";

import { useEffect, useState, useCallback, useRef } from "react";
import { Sparkles } from "lucide-react";
import { useTranslations } from "next-intl";
import { useCopilot } from "@/hooks/use-copilot";
import { CopilotHeader } from "./copilot-header";
import { CopilotMessageList } from "./copilot-message-list";
import { CopilotConversationList } from "./copilot-conversation-list";
import { CopilotComposer } from "./copilot-composer";
import { cn } from "@/lib/utils";

const DEFAULT_WIDTH = 480;
const MIN_WIDTH = 380;
const STORAGE_KEY = "geolyse_geobot_drawer_width";

export function CopilotDrawer() {
  const t = useTranslations("copilot");
  const {
    isOpen,
    openDrawer,
    closeDrawer,
    isHistoryOpen,
    refreshConversations,
  } = useCopilot();

  const [width, setWidth] = useState<number>(DEFAULT_WIDTH);
  const [isDragging, setIsDragging] = useState(false);
  const [isExpanded, setIsExpanded] = useState(false);
  const [savedCompactWidth, setSavedCompactWidth] = useState<number>(DEFAULT_WIDTH);
  const initializedOpenRef = useRef(false);

  // Restore saved width from localStorage on mount
  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {
        const parsed = Number(saved);
        if (!Number.isNaN(parsed) && parsed >= MIN_WIDTH) {
          const maxWidth = Math.max(MIN_WIDTH, window.innerWidth - 40);
          const initialWidth = Math.min(maxWidth, parsed);
          setWidth(initialWidth);
          setSavedCompactWidth(initialWidth);
        }
      }
    } catch {
      // Ignore localStorage read errors
    }
  }, []);

  // Keyboard shortcut: Cmd/Ctrl + J or Cmd/Ctrl + /
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && (e.key === "j" || e.key === "J" || e.key === "/")) {
        e.preventDefault();
        if (isOpen) {
          closeDrawer();
        } else {
          openDrawer();
        }
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, [isOpen, openDrawer, closeDrawer]);

  // Opening the drawer only needs the conversation list. The selected
  // conversation is already loaded by creation/selection; fetching it again
  // here can return an older empty snapshot while the first message is sending.
  useEffect(() => {
    if (!isOpen) {
      initializedOpenRef.current = false;
      return;
    }
    if (initializedOpenRef.current) return;

    initializedOpenRef.current = true;
    void refreshConversations();
  }, [isOpen, refreshConversations]);

  // Drag handle for resizing
  const handleResizeStart = useCallback((e: React.PointerEvent) => {
    e.preventDefault();
    setIsDragging(true);
    setIsExpanded(false);

    const onPointerMove = (ev: PointerEvent) => {
      const maxWidth = Math.max(MIN_WIDTH, window.innerWidth - 30);
      const calculated = window.innerWidth - ev.clientX;
      const newWidth = Math.min(maxWidth, Math.max(MIN_WIDTH, calculated));
      setWidth(newWidth);
      setSavedCompactWidth(newWidth);
    };

    const onPointerUp = (ev: PointerEvent) => {
      setIsDragging(false);
      window.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerup", onPointerUp);

      const maxWidth = Math.max(MIN_WIDTH, window.innerWidth - 30);
      const calculated = window.innerWidth - ev.clientX;
      const finalWidth = Math.min(maxWidth, Math.max(MIN_WIDTH, calculated));
      try {
        localStorage.setItem(STORAGE_KEY, String(finalWidth));
      } catch {
        // Ignore localStorage error
      }
    };

    window.addEventListener("pointermove", onPointerMove);
    window.addEventListener("pointerup", onPointerUp);
  }, []);

  // Toggle between standard and wide/expanded width
  const handleToggleExpand = useCallback(() => {
    if (!isExpanded) {
      // Switch to maximized mode: take ~85% of screen width (max 1350px)
      setSavedCompactWidth(width);
      const targetExpanded = Math.max(MIN_WIDTH, Math.min(1350, Math.round(window.innerWidth * 0.85)));
      setWidth(targetExpanded);
      setIsExpanded(true);
    } else {
      // Restore to compact width
      const targetCompact = savedCompactWidth >= MIN_WIDTH ? savedCompactWidth : DEFAULT_WIDTH;
      setWidth(targetCompact);
      setIsExpanded(false);
    }
  }, [isExpanded, width, savedCompactWidth]);

  return (
    <>
      {/* Floating Trigger Button (Bottom Right) */}
      {!isOpen && (
        <button
          type="button"
          onClick={openDrawer}
          title={`${t("trigger_button")} (⌘J)`}
          className="group fixed bottom-6 right-6 z-40 flex items-center gap-2.5 rounded-full border border-primary/30 bg-primary/95 px-4 py-2.5 text-primary-foreground shadow-[0_10px_30px_rgba(var(--primary-rgb),0.35)] backdrop-blur-md transition-all hover:scale-105 hover:bg-primary active:scale-95"
        >
          <div className="relative flex items-center justify-center">
            <Sparkles className="h-4 w-4 animate-pulse text-amber-300" />
            <span className="absolute -top-1 -right-1 flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-amber-400 opacity-75"></span>
              <span className="relative inline-flex rounded-full h-2 w-2 bg-amber-400"></span>
            </span>
          </div>
          <span className="text-xs font-semibold tracking-wide">
            {t("title")}
          </span>
          <kbd className="hidden sm:inline-block rounded bg-primary-foreground/15 px-1.5 py-0.5 text-[10px] font-mono font-medium text-primary-foreground/90">
            ⌘J
          </kbd>
        </button>
      )}

      {/* Mobile Backdrop (only on small screens) */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 bg-background/60 backdrop-blur-2xs md:hidden"
          onClick={closeDrawer}
        />
      )}

      {/* Slide-over Drawer Panel */}
      <aside
        aria-label="GEObot"
        style={{
          width: isOpen ? `${width}px` : undefined,
          maxWidth: "calc(100vw - 1rem)",
        }}
        className={cn(
          "fixed right-0 top-0 bottom-0 z-50 flex flex-col bg-card/95 backdrop-blur-md border-l border-border shadow-2xl transition-transform duration-300 ease-in-out",
          isOpen ? "translate-x-0" : "translate-x-full pointer-events-none",
          !isDragging && "transition-[width,transform] duration-300 ease-in-out",
          isDragging && "select-none",
        )}
      >
        {/* Left Edge Draggable Resize Handle */}
        <div
          role="separator"
          aria-orientation="vertical"
          title={t("drag_to_resize")}
          onPointerDown={handleResizeStart}
          className={cn(
            "group absolute -left-2 top-0 bottom-0 w-4 cursor-ew-resize z-50 flex items-center justify-center select-none transition-colors",
            isDragging && "bg-primary/20",
          )}
        >
          <div
            className={cn(
              "h-12 w-1 rounded-full bg-border/80 transition-all group-hover:bg-primary group-hover:w-1.5 group-hover:h-16",
              isDragging && "bg-primary w-1.5 h-20 shadow-md",
            )}
          />
        </div>

        <CopilotHeader isExpanded={isExpanded} onToggleExpand={handleToggleExpand} />

        {isHistoryOpen ? (
          <CopilotConversationList />
        ) : (
          <>
            <CopilotMessageList />
            <CopilotComposer />
          </>
        )}
      </aside>
    </>
  );
}
