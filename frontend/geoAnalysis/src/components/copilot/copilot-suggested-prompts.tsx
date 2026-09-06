"use client";

import { MessageSquarePlus } from "lucide-react";
import { useCopilot } from "@/hooks/use-copilot";

interface CopilotSuggestedPromptsProps {
  prompts: string[];
  title?: string;
}

export function CopilotSuggestedPrompts({ prompts, title }: CopilotSuggestedPromptsProps) {
  const { sendMessage, isSending } = useCopilot();

  if (!prompts || prompts.length === 0) return null;

  return (
    <div className="mt-3 pt-1 space-y-1.5">
      {title && (
        <span className="text-[10px] font-medium uppercase tracking-wider text-muted-foreground/70 block">
          {title}
        </span>
      )}
      <div className="flex flex-wrap items-center gap-1.5">
        {prompts.map((prompt, index) => (
          <button
            key={`${prompt}-${index}`}
            type="button"
            onClick={() => sendMessage(prompt)}
            disabled={isSending}
            className="inline-flex items-center gap-1.5 rounded-full border border-primary/20 bg-primary/5 px-2.5 py-1 text-xs font-medium text-primary transition-all hover:border-primary/40 hover:bg-primary/10 active:scale-[0.98] disabled:opacity-50 disabled:pointer-events-none text-left"
          >
            <MessageSquarePlus className="h-3 w-3 shrink-0" />
            <span className="truncate max-w-[280px]">{prompt}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
