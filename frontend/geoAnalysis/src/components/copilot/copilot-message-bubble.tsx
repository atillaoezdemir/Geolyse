"use client";

import { useState, useMemo, type ReactNode } from "react";
import { Sparkles, User, Copy, Check, Pencil } from "lucide-react";
import { useTranslations } from "next-intl";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { CopilotMessage } from "@/api/types";
import { useCopilot } from "@/hooks/use-copilot";
import { CopilotSourceList } from "./copilot-source-list";
import { CopilotNavigationActions } from "./copilot-navigation-actions";
import { CopilotPendingActionCard } from "./copilot-pending-action-card";
import { CopilotSuggestedPrompts } from "./copilot-suggested-prompts";

export interface MetricScoreBarProps {
  label: string;
  score: number;
}

export function MetricScoreBar({ label, score }: MetricScoreBarProps) {
  const clampedScore = Math.min(100, Math.max(0, score));

  // Score pill: Green (>= 75), Amber (50 - 74), Red (< 50)
  // Progress bar: h-1.5 w-full rounded-full bg-muted/80 overflow-hidden with colored inner fill
  // transition-all duration-500 (emerald if >=75, amber if >=50, red if <50)
  const isHigh = clampedScore >= 75;
  const isMedium = clampedScore >= 50 && clampedScore < 75;

  const pillClass = isHigh
    ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border-emerald-500/20"
    : isMedium
      ? "bg-amber-500/10 text-amber-600 dark:text-amber-400 border-amber-500/20"
      : "bg-red-500/10 text-red-600 dark:text-red-400 border-red-500/20";

  const fillClass = isHigh
    ? "bg-emerald-500"
    : isMedium
      ? "bg-amber-500"
      : "bg-red-500";

  return (
    <div className="my-1.5 w-full max-w-sm rounded-lg border border-border/60 bg-background/50 p-2 shadow-2xs backdrop-blur-xs">
      <div className="mb-1.5 flex items-center justify-between text-xs">
        <span className="font-medium text-foreground/90">{label}</span>
        <span
          className={`inline-flex items-center rounded-md px-1.5 py-0.5 font-mono text-[11px] font-semibold border ${pillClass}`}
        >
          {clampedScore}/100
        </span>
      </div>
      <div className="h-1.5 w-full rounded-full bg-muted/80 overflow-hidden">
        <div
          className={`h-full rounded-full ${fillClass} transition-all duration-500`}
          style={{ width: `${clampedScore}%` }}
        />
      </div>
    </div>
  );
}

function extractText(node: ReactNode): string {
  if (typeof node === "string") return node;
  if (typeof node === "number") return String(node);
  if (!node) return "";
  if (Array.isArray(node)) return node.map(extractText).join("");
  if (typeof node === "object" && node !== null && "props" in node) {
    return extractText((node as { props?: { children?: ReactNode } }).props?.children);
  }
  return "";
}

interface ParsedMetric {
  label: string;
  score: number;
}

function findMetricScores(text: string): ParsedMetric[] {
  if (!text) return [];
  // Match patterns like: (Coverage|Evidence|Coherence|Clarity|Authority|Citation|GEO Score|Score):\s*(\d{1,3})(?:\/100|%|\s*points)?
  const regex = /(?:^|[^\w])(Coverage|Evidence|Coherence|Clarity|Authority|Citation|GEO\s*Score|Score):\s*(\d{1,3})(?:\s*(?:\/\s*100|%|points?))?/gi;
  const matches: ParsedMetric[] = [];
  let match: RegExpExecArray | null;

  while ((match = regex.exec(text)) !== null) {
    const rawLabel = match[1];
    const scoreVal = parseInt(match[2], 10);
    if (!isNaN(scoreVal) && scoreVal <= 100) {
      const normalizedLabel =
        rawLabel.toLowerCase().replace(/\s+/g, " ") === "geo score"
          ? "GEO Score"
          : rawLabel.charAt(0).toUpperCase() + rawLabel.slice(1);
      matches.push({ label: normalizedLabel, score: scoreVal });
    }
  }

  return matches;
}

function hasDirectParagraphChild(children: ReactNode): boolean {
  if (!children) return false;
  if (Array.isArray(children)) {
    return children.some(
      (child) =>
        typeof child === "object" &&
        child !== null &&
        "type" in child &&
        (child.type === "p" || (typeof child.type === "function" && (child.type as { name?: string }).name === "p"))
    );
  }
  return (
    typeof children === "object" &&
    children !== null &&
    "type" in children &&
    (children.type === "p" || (typeof children.type === "function" && (children.type as { name?: string }).name === "p"))
  );
}

interface CopilotMessageBubbleProps {
  message: CopilotMessage;
  isLatestAssistant?: boolean;
}

export function CopilotMessageBubble({
  message,
  isLatestAssistant,
}: CopilotMessageBubbleProps) {
  const t = useTranslations("copilot");
  const { setComposerText, screenType, scope, activeConversation } = useCopilot();
  const [copied, setCopied] = useState(false);
  const isUser = message.role === "user";

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Ignore clipboard write error
    }
  };

  const isLatestAssistantResponse = useMemo(() => {
    if (isLatestAssistant !== undefined) return isLatestAssistant;
    if (!activeConversation?.messages) return false;
    for (let i = activeConversation.messages.length - 1; i >= 0; i--) {
      if (activeConversation.messages[i].role === "assistant") {
        return activeConversation.messages[i].id === message.id;
      }
    }
    return false;
  }, [isLatestAssistant, activeConversation?.messages, message.id]);

  const followUpPrompts = useMemo(() => {
    if (message.suggested_prompts && message.suggested_prompts.length > 0) {
      return message.suggested_prompts;
    }
    if (isLatestAssistantResponse) {
      switch (screenType) {
        case "recommendations":
          return [
            t("follow_up_prioritize"),
            t("follow_up_explain_criteria"),
            t("follow_up_fix_page"),
          ];
        case "research_page":
          return [
            t("follow_up_fix_page"),
            t("follow_up_missing_content"),
            t("follow_up_explain_criteria"),
          ];
        case "research_pdf":
        case "research_overview":
          return [
            t("follow_up_fix_page"),
            t("follow_up_missing_content"),
            t("follow_up_prioritize"),
          ];
        case "geo_score":
        case "geo_insights":
          return [
            t("follow_up_explain_criteria"),
            t("follow_up_prioritize"),
            t("follow_up_improve_score"),
          ];
        case "benchmarks":
          return [
            t("follow_up_competitor_comparison"),
            t("follow_up_prioritize"),
            t("follow_up_improve_score"),
          ];
        case "keywords":
        case "ai_engines":
          return [
            t("follow_up_citation_authority"),
            t("follow_up_prioritize"),
            t("follow_up_improve_score"),
          ];
        default:
          if (scope === "global") {
            return [
              t("follow_up_calculate_score"),
              t("follow_up_prioritize"),
              t("starter_global_3"),
            ];
          }
          return [
            t("follow_up_prioritize"),
            t("follow_up_explain_criteria"),
            t("follow_up_fix_page"),
          ];
      }
    }
    return [];
  }, [message.suggested_prompts, isLatestAssistantResponse, screenType, scope, t]);

  if (isUser) {
    return (
      <div className="group flex justify-end pl-10">
        <div className="flex items-start gap-2 max-w-[90%]">
          <button
            type="button"
            onClick={() => setComposerText(message.content)}
            title={t("edit_message")}
            aria-label={t("edit_message")}
            className="mt-1 opacity-0 group-hover:opacity-100 transition-opacity p-1.5 rounded-md text-muted-foreground hover:text-foreground hover:bg-muted/80 focus:opacity-100 shrink-0"
          >
            <Pencil className="h-3.5 w-3.5" />
          </button>
          <div className="rounded-2xl rounded-tr-xs bg-primary px-4 py-2.5 text-xs sm:text-sm text-primary-foreground shadow-xs leading-relaxed whitespace-pre-wrap break-words">
            {message.content}
          </div>
          <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-primary/20 text-primary text-xs mt-0.5">
            <User className="h-3.5 w-3.5" />
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex justify-start pr-4">
      <div className="flex items-start gap-2.5 w-full">
        <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary ring-1 ring-primary/20 mt-0.5">
          <Sparkles className="h-3.5 w-3.5" />
        </div>

        <div className="flex-1 overflow-hidden rounded-2xl rounded-tl-xs border border-border/80 bg-muted/30 p-4 shadow-2xs">
          {/* Main Markdown Content */}
          <div className="copilot-markdown text-xs sm:text-sm leading-relaxed text-foreground break-words font-normal">
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                p: ({ children }) => {
                  const text = extractText(children);
                  const metrics = findMetricScores(text);
                  if (metrics.length === 0) {
                    return <p className="mb-2.5 last:mb-0 leading-relaxed">{children}</p>;
                  }
                  return (
                    <div className="mb-2.5 last:mb-0">
                      <p className="leading-relaxed">{children}</p>
                      <div className="mt-1.5 space-y-1.5">
                        {metrics.map((m, idx) => (
                          <MetricScoreBar
                            key={`${m.label}-${m.score}-${idx}`}
                            label={m.label}
                            score={m.score}
                          />
                        ))}
                      </div>
                    </div>
                  );
                },
                ul: ({ children }) => <ul className="my-2 list-disc pl-4 space-y-1">{children}</ul>,
                ol: ({ children }) => <ol className="my-2 list-decimal pl-4 space-y-1">{children}</ol>,
                li: ({ children }) => {
                  const hasParagraph = hasDirectParagraphChild(children);
                  const text = extractText(children);
                  const metrics = !hasParagraph ? findMetricScores(text) : [];
                  return (
                    <li className="leading-relaxed">
                      {children}
                      {metrics.length > 0 && (
                        <div className="mt-1.5 mb-1 space-y-1.5">
                          {metrics.map((m, idx) => (
                            <MetricScoreBar
                              key={`${m.label}-${m.score}-${idx}`}
                              label={m.label}
                              score={m.score}
                            />
                          ))}
                        </div>
                      )}
                    </li>
                  );
                },
                strong: ({ children }) => <strong className="font-semibold text-foreground">{children}</strong>,
                em: ({ children }) => <em className="italic">{children}</em>,
                h1: ({ children }) => (
                  <h1 className="text-base font-bold text-foreground mt-3 mb-1.5 first:mt-0">{children}</h1>
                ),
                h2: ({ children }) => (
                  <h2 className="text-sm font-semibold text-foreground mt-2.5 mb-1 first:mt-0">{children}</h2>
                ),
                h3: ({ children }) => (
                  <h3 className="text-xs font-semibold text-foreground mt-2 mb-1 first:mt-0">{children}</h3>
                ),
                code: ({ className, children, ...props }) => {
                  const isInline = !className?.includes("language-");
                  if (isInline) {
                    return (
                      <code
                        className="rounded bg-muted/80 px-1.5 py-0.5 font-mono text-[11px] sm:text-xs font-medium text-foreground border border-border/60"
                        {...props}
                      >
                        {children}
                      </code>
                    );
                  }
                  return (
                    <code
                      className="block rounded-lg bg-muted/90 p-3 font-mono text-[11px] sm:text-xs text-foreground overflow-x-auto border border-border my-2"
                      {...props}
                    >
                      {children}
                    </code>
                  );
                },
                pre: ({ children }) => <pre className="my-2 overflow-x-auto">{children}</pre>,
                a: ({ href, children }) => (
                  <a
                    href={href}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-primary font-medium underline underline-offset-2 hover:text-primary/80 transition-colors"
                  >
                    {children}
                  </a>
                ),
                blockquote: ({ children }) => (
                  <blockquote className="border-l-2 border-primary/50 pl-3 italic text-muted-foreground my-2">
                    {children}
                  </blockquote>
                ),
                table: ({ children }) => (
                  <div className="my-2 overflow-x-auto rounded-lg border border-border">
                    <table className="w-full text-left text-xs">{children}</table>
                  </div>
                ),
                th: ({ children }) => (
                  <th className="border-b border-border bg-muted/50 p-2 font-semibold">{children}</th>
                ),
                td: ({ children }) => (
                  <td className="border-b border-border/50 p-2 last:border-b-0">{children}</td>
                ),
              }}
            >
              {message.content}
            </ReactMarkdown>
          </div>

          {/* 1. Sources */}
          {message.sources && message.sources.length > 0 && (
            <CopilotSourceList sources={message.sources} />
          )}

          {/* 2. Navigation Actions */}
          {message.actions && message.actions.length > 0 && (
            <CopilotNavigationActions actions={message.actions} />
          )}

          {/* 3. Pending Action Mutation Card */}
          {message.pending_action && (
            <CopilotPendingActionCard pendingAction={message.pending_action} />
          )}

          {/* 4. Suggested Prompts / Dynamic Follow-up Chips */}
          {followUpPrompts && followUpPrompts.length > 0 && (
            <CopilotSuggestedPrompts
              prompts={followUpPrompts}
              title={t("follow_up_title")}
            />
          )}

          {/* Copy Message to Clipboard */}
          <div className="mt-2.5 flex items-center justify-end pt-1 border-t border-border/30">
            <button
              type="button"
              onClick={handleCopy}
              title={copied ? t("message_copied") : t("copy_message")}
              className="inline-flex items-center gap-1.5 rounded-md px-2 py-0.5 text-[10px] font-medium text-muted-foreground/70 transition-colors hover:bg-muted hover:text-foreground active:scale-95"
            >
              {copied ? (
                <>
                  <Check className="h-3 w-3 text-emerald-500" />
                  <span className="text-emerald-600 dark:text-emerald-400 font-medium">
                    {t("message_copied")}
                  </span>
                </>
              ) : (
                <>
                  <Copy className="h-3 w-3" />
                  <span>{t("copy_message")}</span>
                </>
              )}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export function CopilotTypingBubble() {
  return (
    <div className="flex justify-start pr-4">
      <div className="flex items-start gap-2.5">
        <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary ring-1 ring-primary/20 animate-pulse">
          <Sparkles className="h-3.5 w-3.5" />
        </div>
        <div className="flex items-center gap-1.5 rounded-2xl rounded-tl-xs border border-border/70 bg-muted/40 px-4 py-3 shadow-2xs">
          <span className="h-2 w-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: "0ms" }} />
          <span className="h-2 w-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: "150ms" }} />
          <span className="h-2 w-2 rounded-full bg-primary/60 animate-bounce" style={{ animationDelay: "300ms" }} />
        </div>
      </div>
    </div>
  );
}
