"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import { Bot, Check, Save, Settings2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { apiFetch } from "@/lib/auth";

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
  const [config, setConfig] = useState<Config | null>(null);
  const [savingId, setSavingId] = useState<string | null>(null);
  const [error, setError] = useState<string>("");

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
        <Header />
        <div className="rounded-2xl border border-border bg-background p-8 text-sm text-muted-foreground">
          {error || t("loading")}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      <Header />

      <section className="rounded-2xl border border-border bg-background p-6">
        <h2 className="flex items-center gap-2 text-xl font-semibold text-foreground">
          <Settings2 size={20} />
          {t("mapping_title")}
        </h2>
        <div className="mt-5 grid gap-4 xl:grid-cols-2">
          {config.content_types.map((contentType) => (
            <div key={contentType.id} className="rounded-2xl border border-border p-4">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <p className="font-semibold text-foreground">
                    {localizedContentTypeName(contentType, t)}
                  </p>
                  <p className="mt-1 text-xs leading-5 text-muted-foreground">
                    {localizedContentTypeDescription(contentType, t)}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => saveMapping(contentType)}
                  className="inline-flex shrink-0 items-center gap-2 rounded-xl border border-border px-3 py-2 text-xs font-medium"
                >
                  <Save size={14} />
                  {savingId === contentType.id ? t("saving") : t("save")}
                </button>
              </div>
              <div className="mt-4 grid gap-2 sm:grid-cols-2">
                {config.criteria.map((criterion) => (
                  <label key={criterion.code} className="flex items-center gap-2 text-sm">
                    <input
                      type="checkbox"
                      checked={contentType.enabled_criteria.includes(criterion.code)}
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
                    <span>{localizedCriterionName(criterion, t)}</span>
                  </label>
                ))}
              </div>
            </div>
          ))}
        </div>
      </section>

      <section className="rounded-2xl border border-border bg-background p-6">
        <h2 className="flex items-center gap-2 text-xl font-semibold text-foreground">
          <Bot size={20} />
          {t("steps_title")}
        </h2>
        <div className="mt-5 space-y-4">
          {config.steps.map((step) => (
            <div key={step.id} className="rounded-2xl border border-border p-4">
              <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
                <div>
                  <p className="font-semibold text-foreground">
                    {step.name}
                    {step.criterion_id ? (
                      <span className="ml-2 text-xs font-normal text-muted-foreground">
                        {localizedCriterionName(criterionById.get(step.criterion_id), t)}
                      </span>
                    ) : null}
                  </p>
                  <p className="mt-1 text-xs text-muted-foreground">
                    {step.parser_code}
                    {step.depends_on_step_code ? ` · ${t("depends_on")} ${step.depends_on_step_code}` : ""}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => saveStep(step)}
                  className="inline-flex w-fit items-center gap-2 rounded-xl bg-primary px-3 py-2 text-xs font-medium text-primary-foreground"
                >
                  {savingId === step.id ? <Check size={14} /> : <Save size={14} />}
                  {savingId === step.id ? t("saving") : t("save_prompt")}
                </button>
              </div>
              <textarea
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
                className="mt-4 min-h-64 w-full rounded-xl border border-border bg-card p-3 font-mono text-xs leading-5 outline-none"
              />
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}

function Header() {
  const t = useTranslations("ai_pipeline_admin");

  return (
    <div>
      <p className="text-sm font-medium text-primary">{t("badge")}</p>
      <h1 className="mt-1 text-4xl font-bold tracking-tight text-foreground">{t("title")}</h1>
      <p className="mt-2 max-w-3xl text-muted-foreground">{t("subtitle")}</p>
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
