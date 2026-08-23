"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";
import { ArrowLeft, Bot, Braces, Check, Info, Save, Settings2, Target } from "lucide-react";
import { useTranslations } from "next-intl";
import { apiFetch } from "@/lib/auth";
import Link from "next/link";
import { useParams } from "next/navigation";
import { cn } from "@/lib/utils";
import { useProjects } from "@/hooks/use-project-data";

type Criterion = {
  id: string;
  code: string;
  name: string;
  description: string;
  weight: number;
  is_active: boolean;
};

type Step = {
  id: string;
  criterion_id: string | null;
  code: string;
  name: string;
  description: string;
  prompt_template: string;
  input_keys: string[];
  parser_code: string;
  depends_on_step_code: string | null;
  is_active: boolean;
};

type ContentType = {
  id: string;
  code: string;
  name: string;
  description: string;
  is_active: boolean;
  enabled_criteria: string[];
};

type Config = {
  content_types: ContentType[];
  criteria: Criterion[];
  steps: Step[];
};

const apiBaseUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export default function AiPipelineAdminPage() {
  const t = useTranslations("ai_pipeline_admin");
  const params = useParams();
  const locale = (params.locale as string) || "en";
  const [config, setConfig] = useState<Config | null>(null);
  const [savingId, setSavingId] = useState<string | null>(null);
  const [error, setError] = useState<string>("");
  const projects = useProjects();
  const settingsHref = projects.data?.[0]
    ? `/${locale}/projects/${projects.data[0].id}/settings`
    : `/${locale}/projects`;

  const loadConfig = useCallback(async () => {
    try {
      const response = await apiFetch(`${apiBaseUrl}/admin/ai-pipeline/config`, { cache: "no-store" });
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      setConfig(await response.json());
    } catch {
      setError(t("config_error"));
    }
  }, [t]);

  useEffect(() => {
    void loadConfig();
  }, [loadConfig]);

  async function saveStep(step: Step) {
    setSavingId(step.id);
    try {
      const response = await apiFetch(`${apiBaseUrl}/admin/ai-pipeline/steps/${step.id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          prompt_template: step.prompt_template,
          is_active: step.is_active,
        }),
      });
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const updated: Step = await response.json();
      setConfig((current) =>
        current
          ? { ...current, steps: current.steps.map((item) => (item.id === updated.id ? updated : item)) }
          : current
      );
    } finally {
      setSavingId(null);
    }
  }

  async function saveMapping(contentType: ContentType) {
    setSavingId(contentType.id);
    try {
      const response = await apiFetch(
        `${apiBaseUrl}/admin/ai-pipeline/content-types/${contentType.id}/criteria`,
        {
          method: "PUT",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ enabled_criteria: contentType.enabled_criteria }),
        }
      );
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
      }
      const updated: ContentType = await response.json();
      setConfig((current) =>
        current
          ? {
              ...current,
              content_types: current.content_types.map((item) =>
                item.id === updated.id ? updated : item
              ),
            }
          : current
      );
    } finally {
      setSavingId(null);
    }
  }

  const criterionById = useMemo(() => {
    const map = new Map<string, Criterion>();
    config?.criteria.forEach((criterion) => map.set(criterion.id, criterion));
    return map;
  }, [config]);

  if (!config) {
    return (
      <div className="space-y-6">
        <Header settingsHref={settingsHref} />
        <div className="rounded-2xl border border-border bg-background p-8 text-sm text-muted-foreground">
          {error || t("loading")}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <Header settingsHref={settingsHref} />

      <section className="rounded-[2.5rem] border border-border/50 bg-card/40 p-6 shadow-xl backdrop-blur-xl md:p-8">
        <h2 className="flex items-center gap-3 text-xl font-black uppercase tracking-tight text-foreground">
          <Settings2 size={20} />
          {t("mapping_title")}
        </h2>
        <div className="mt-6 grid gap-5 xl:grid-cols-2">
          {config.content_types.map((contentType) => (
            <div key={contentType.id} className="rounded-3xl border border-border/60 bg-background/40 p-5 shadow-lg">
              <div className="flex items-start justify-between gap-4">
                <div className="min-w-0">
                  <p className="text-base font-black uppercase tracking-tight text-foreground">
                    {localizedContentTypeName(contentType, t)}
                  </p>
                  <p className="mt-2 text-xs font-medium leading-5 text-muted-foreground">
                    {localizedContentTypeDescription(contentType, t)}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => saveMapping(contentType)}
                  className="inline-flex h-10 shrink-0 items-center gap-2 rounded-xl border border-primary bg-primary px-4 text-[10px] font-black uppercase tracking-widest text-primary-foreground transition-all hover:bg-primary/90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50 active:scale-95"
                >
                  <Save size={14} />
                  {savingId === contentType.id ? t("saving") : t("save")}
                </button>
              </div>
              <div className="mt-5 grid gap-3 sm:grid-cols-2">
                {config.criteria.map((criterion) => {
                  const isEnabled = contentType.enabled_criteria.includes(criterion.code);

                  return (
                    <div
                      key={criterion.code}
                      className={cn(
                        "group flex items-center justify-between gap-3 rounded-2xl border p-3 transition-all hover:border-primary/60 hover:bg-primary/5",
                        isEnabled ? "border-primary/50 bg-primary/10" : "border-border/60 bg-muted/30"
                      )}
                    >
                      <input
                        id={`${contentType.id}-${criterion.code}`}
                        className="sr-only"
                        type="checkbox"
                        checked={isEnabled}
                        onChange={(event) => {
                          const checked = event.target.checked;
                          setConfig((current) =>
                            current
                              ? {
                                  ...current,
                                  content_types: current.content_types.map((item) => {
                                    if (item.id !== contentType.id) {
                                      return item;
                                    }
                                    const next = checked
                                      ? [...item.enabled_criteria, criterion.code]
                                      : item.enabled_criteria.filter((code) => code !== criterion.code);
                                    return { ...item, enabled_criteria: next };
                                  }),
                                }
                              : current
                          );
                        }}
                      />
                      <label
                        htmlFor={`${contentType.id}-${criterion.code}`}
                        className="flex min-w-0 flex-1 cursor-pointer items-center gap-3"
                      >
                        <span className={cn(
                          "flex size-5 shrink-0 items-center justify-center rounded-md border text-primary-foreground transition-all peer-focus-visible:ring-2 peer-focus-visible:ring-primary/50",
                          isEnabled ? "border-primary bg-primary" : "border-border bg-card"
                        )}>
                          {isEnabled && <Check size={13} />}
                        </span>
                        <span className="flex min-w-0 items-center gap-2 text-sm font-bold text-foreground">
                          <span>{localizedCriterionName(criterion, t)}</span>
                        </span>
                      </label>
                      <span className="group/criterion-info relative inline-flex shrink-0">
                        <button
                          type="button"
                          aria-label={t("criterion_info")}
                          className="inline-flex size-6 items-center justify-center rounded-full text-muted-foreground transition-colors hover:bg-primary/10 hover:text-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50"
                        >
                          <Info size={16} />
                        </button>
                        <span
                          role="tooltip"
                          className="pointer-events-none invisible absolute bottom-full right-0 z-30 mb-3 w-72 rounded-xl border border-border bg-card px-4 py-3 text-left text-[11px] font-medium leading-4 text-muted-foreground opacity-0 shadow-xl transition-all group-hover/criterion-info:visible group-hover/criterion-info:opacity-100 group-focus-within/criterion-info:visible group-focus-within/criterion-info:opacity-100"
                        >
                          {localizedCriterionDescription(criterion, t)}
                        </span>
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="rounded-[2.5rem] border border-border/50 bg-card/40 p-6 shadow-xl backdrop-blur-xl md:p-8">
        <h2 className="flex items-center gap-3 text-xl font-black uppercase tracking-tight text-foreground">
          <Bot size={20} />
          {t("steps_title")}
        </h2>
        <div className="mt-5 space-y-4">
          {groupRelatedSteps(config.steps).map((stepGroup) => (
            <div
              key={stepGroup.map((step) => step.id).join("-")}
              className={cn(
                stepGroup.length > 1 && "rounded-3xl border border-border/60 bg-muted/20 p-3"
              )}
            >
              <div className="space-y-4">
                {stepGroup.map((step) => {
            const isContentTypeDetector = step.code === "detectContentType" || step.name === "detectContentType";

            return (
              <div key={step.id} className="rounded-2xl border border-border/60 bg-background/40 p-5 shadow-sm">
              <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
                <div className="min-w-0">
                  <p className="text-base font-bold text-foreground">{step.name}</p>
                </div>
                <button
                  type="button"
                  onClick={() => saveStep(step)}
                  className="inline-flex w-fit items-center gap-2 rounded-xl bg-primary px-4 py-2 text-xs font-medium text-primary-foreground transition-all hover:bg-primary/90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50 active:scale-95"
                >
                  {savingId === step.id ? <Check size={14} /> : <Save size={14} />}
                  {savingId === step.id ? t("saving") : t("save_prompt")}
                </button>
              </div>
              <div className="mt-5 grid gap-3 sm:grid-cols-2 xl:grid-cols-3">
                {!isContentTypeDetector && (
                  <StepMeta icon={Target} label={t("criterion_label")}>
                    {step.criterion_id
                    ? localizedCriterionName(criterionById.get(step.criterion_id), t)
                    : t("no_criterion")}
                  </StepMeta>
                )}
                <StepMeta icon={Braces} label={t("output_label")} valueClassName="font-mono">
                  {step.parser_code}
                </StepMeta>
              </div>
              <div className="mt-5 rounded-2xl border border-border/60 bg-card/30 p-3">
                <label
                  htmlFor={`prompt-${step.id}`}
                  className="block px-1 pb-2 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground"
                >
                  {t("prompt_template")}
                </label>
                <textarea
                  id={`prompt-${step.id}`}
                  value={step.prompt_template}
                  onChange={(event) => {
                    const prompt = event.target.value;
                    setConfig((current) =>
                      current
                        ? {
                            ...current,
                            steps: current.steps.map((item) =>
                              item.id === step.id ? { ...item, prompt_template: prompt } : item
                            ),
                          }
                        : current
                    );
                  }}
                  className="min-h-56 w-full resize-y rounded-xl border border-border/70 bg-background/60 px-4 py-3 font-mono text-xs leading-5 text-foreground outline-none transition-colors placeholder:text-muted-foreground/60 hover:border-border focus:border-primary/60 focus:ring-2 focus:ring-primary/20"
                />
              </div>
              </div>
            );
                })}
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function StepMeta({
  icon: Icon,
  label,
  children,
  valueClassName,
}: {
  icon: typeof Target;
  label: string;
  children: ReactNode;
  valueClassName?: string;
}) {
  return (
    <div className="min-w-0 rounded-xl border border-border/60 bg-background/50 px-3 py-2.5">
      <div className="flex items-center gap-2 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
        <Icon size={13} className="shrink-0 text-primary" />
        <span>{label}</span>
      </div>
      <p className={cn("mt-1 truncate text-xs font-medium text-foreground", valueClassName)}>{children}</p>
    </div>
  );
}

function groupRelatedSteps(steps: Step[]): Step[][] {
  const stepsByCode = new Map(steps.map((step) => [step.code, step]));
  const visited = new Set<string>();
  const groups: Step[][] = [];

  for (const step of steps) {
    if (visited.has(step.id)) {
      continue;
    }

    const connectedIds = new Set<string>();
    const queue = [step];

    while (queue.length > 0) {
      const current = queue.shift();
      if (!current || connectedIds.has(current.id)) {
        continue;
      }

      connectedIds.add(current.id);
      visited.add(current.id);

      const parent = current.depends_on_step_code
        ? stepsByCode.get(current.depends_on_step_code)
        : undefined;
      if (parent) {
        queue.push(parent);
      }

      steps
        .filter((candidate) => candidate.depends_on_step_code === current.code)
        .forEach((candidate) => queue.push(candidate));
    }

    groups.push(steps.filter((candidate) => connectedIds.has(candidate.id)));
  }

  return groups;
}

function Header({ settingsHref }: { settingsHref: string }) {
  const t = useTranslations("ai_pipeline_admin");

  return (
    <div className="space-y-5">
      <Link
        href={settingsHref}
        className="inline-flex items-center gap-2 text-sm font-medium text-muted-foreground transition-colors hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50"
      >
        <ArrowLeft size={16} />
        {t("back_to_settings")}
      </Link>
      <div>
        <h1 className="text-4xl font-black uppercase tracking-tight text-foreground">{t("title")}</h1>
        <p className="mt-2 max-w-3xl text-sm font-bold text-muted-foreground">{t("subtitle")}</p>
      </div>
    </div>
  );
}

function localizedContentTypeName(
  contentType: ContentType,
  t: ReturnType<typeof useTranslations>,
) {
  return t(`content_types.${contentType.code}.name`) || contentType.name;
}

function localizedContentTypeDescription(
  contentType: ContentType,
  t: ReturnType<typeof useTranslations>,
) {
  return t(`content_types.${contentType.code}.description`) || contentType.description;
}

function localizedCriterionName(
  criterion: Criterion | undefined,
  t: ReturnType<typeof useTranslations>,
) {
  if (!criterion) {
    return "";
  }

  return t(`criteria.${criterion.code}.name`) || criterion.name;
}

function localizedCriterionDescription(
  criterion: Criterion,
  t: ReturnType<typeof useTranslations>,
) {
  const key = `criteria.${criterion.code}.description`;
  return t.has(key) ? t(key) : "";
}
