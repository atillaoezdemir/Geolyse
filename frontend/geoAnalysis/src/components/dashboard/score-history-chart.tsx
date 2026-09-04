"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { AlertCircle, ChevronDown, LoaderCircle, RotateCcw } from "lucide-react";
import { useLocale, useTranslations } from "next-intl";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import type { ProjectScoreHistory } from "@/api/types";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { AppSelect } from "@/components/ui/app-select";
import {
  filterScoreChartData,
  type HistoryRange,
  type ScoreChartPoint,
  type ScoreSeries,
  toScoreChartData,
} from "@/components/dashboard/score-history-data";

const CATEGORY_COLORS = ["#63C2D2", "#8B7CF6", "#F59E0B", "#F472B6", "#84CC16", "#FB7185"];

export function ScoreHistoryChart({
  history,
  loading,
  error,
  onRetry,
}: {
  history: ProjectScoreHistory | null;
  loading: boolean;
  error: string | null;
  onRetry: () => void;
}) {
  const t = useTranslations("score_history");

  return (
    <Card>
      <CardHeader className="gap-1 sm:flex-row sm:items-start sm:justify-between sm:space-y-0">
        <div>
          <CardTitle className="text-lg">{t("title")}</CardTitle>
          <CardDescription className="mt-1">{t("subtitle")}</CardDescription>
        </div>
      </CardHeader>
      <CardContent>
        {loading ? (
          <div className="flex h-80 items-center justify-center rounded-lg bg-muted/40 text-sm text-muted-foreground">
            <LoaderCircle className="mr-2 animate-spin" size={18} /> {t("loading")}
          </div>
        ) : error ? (
          <div className="flex min-h-56 flex-col items-center justify-center rounded-lg border border-destructive/30 bg-destructive/5 p-6 text-center">
            <AlertCircle className="text-destructive" size={24} />
            <p className="mt-3 font-medium">{t("error")}</p>
            <p className="mt-1 text-sm text-muted-foreground">{error}</p>
            <button className="mt-4 inline-flex items-center gap-2 rounded-md border px-3 py-2 text-sm" onClick={onRetry} type="button">
              <RotateCcw size={15} /> {t("retry")}
            </button>
          </div>
        ) : !history?.points.length ? (
          <div className="flex min-h-56 flex-col items-center justify-center rounded-lg border border-dashed p-8 text-center">
            <p className="font-medium">{t("empty_title")}</p>
            <p className="mt-2 max-w-lg text-sm text-muted-foreground">{t("empty_description")}</p>
          </div>
        ) : (
          <ScoreHistoryContent history={history} />
        )}
      </CardContent>
    </Card>
  );
}

function ScoreHistoryContent({ history }: { history: ProjectScoreHistory }) {
  const t = useTranslations("score_history");
  const locale = useLocale();
  const chart = useMemo(() => toScoreChartData(history), [history]);
  const [range, setRange] = useState<HistoryRange>("all");
  const [visibleCategories, setVisibleCategories] = useState<Set<string>>(
    () => new Set(chart.categories.slice(0, 3).map((category) => category.code)),
  );
  const categoryMenuRef = useRef<HTMLDetailsElement>(null);
  const points = useMemo(() => filterScoreChartData(chart.points, range), [chart.points, range]);
  const dateFormatter = useMemo(
    () => new Intl.DateTimeFormat(locale, { day: "2-digit", month: "short", year: "2-digit" }),
    [locale],
  );

  function toggleCategory(code: string) {
    setVisibleCategories((current) => {
      const next = new Set(current);
      if (next.has(code)) next.delete(code);
      else next.add(code);
      return next;
    });
  }

  useEffect(() => {
    const closeOnOutsidePointer = (event: MouseEvent) => {
      if (categoryMenuRef.current && !categoryMenuRef.current.contains(event.target as Node)) {
        categoryMenuRef.current.open = false;
      }
    };
    document.addEventListener("mousedown", closeOnOutsidePointer);
    return () => document.removeEventListener("mousedown", closeOnOutsidePointer);
  }, []);

  return (
    <div>
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-xs text-muted-foreground">
          <LegendItem color="var(--primary)" label={t("overall")} strong />
          {chart.categories.map((category, index) =>
            visibleCategories.has(category.code) ? (
              <LegendItem key={category.code} color={CATEGORY_COLORS[index % CATEGORY_COLORS.length]} label={category.name} />
            ) : null,
          )}
        </div>
        <div className="flex items-center gap-2">
          {chart.categories.length > 0 && (
            <details ref={categoryMenuRef} className="relative">
              <summary className="flex cursor-pointer list-none items-center gap-2 rounded-xl border bg-background px-3.5 py-2.5 text-sm font-medium transition hover:border-primary/50">
                {t("categories")} <ChevronDown size={14} />
              </summary>
              <div className="absolute right-0 z-20 mt-1.5 max-h-64 min-w-64 overflow-auto rounded-2xl border bg-popover p-1.5 text-popover-foreground shadow-xl">
                {chart.categories.map((category) => (
                  <label className="flex cursor-pointer items-center gap-2 rounded-xl px-3 py-2.5 text-sm hover:bg-muted" key={category.code}>
                    <input checked={visibleCategories.has(category.code)} onChange={() => toggleCategory(category.code)} type="checkbox" />
                    {category.name}
                  </label>
                ))}
              </div>
            </details>
          )}
          <AppSelect value={range} onValueChange={(value) => setRange(value as HistoryRange)} buttonClassName="rounded-md py-2" options={[{ value: "30d", label: t("range_30") }, { value: "90d", label: t("range_90") }, { value: "365d", label: t("range_365") }, { value: "all", label: t("range_all") }]} />
        </div>
      </div>

      {points.length === 0 ? (
        <div className="flex h-72 items-center justify-center rounded-lg border border-dashed text-sm text-muted-foreground">{t("range_empty")}</div>
      ) : (
        <div className="h-80 w-full" role="img" aria-label={t("aria_label")}>
          <ResponsiveContainer width="100%" height="100%">
            <LineChart accessibilityLayer data={points} margin={{ top: 8, right: 12, bottom: 0, left: -16 }}>
              <CartesianGrid stroke="var(--border)" strokeDasharray="4 4" vertical={false} />
              <XAxis dataKey="analysisAt" minTickGap={28} stroke="var(--muted-foreground)" tickFormatter={(value: string) => dateFormatter.format(new Date(value))} tickLine={false} />
              <YAxis domain={[history.score_min, history.score_max]} stroke="var(--muted-foreground)" tickLine={false} width={48} />
              <Tooltip content={<ScoreTooltip categories={chart.categories} locale={locale} overallLabel={t("overall")} />} cursor={{ stroke: "var(--muted-foreground)", strokeDasharray: "4 4" }} />
              <Line activeDot={{ r: 5 }} connectNulls={false} dataKey="overall" dot={{ r: points.length === 1 ? 5 : 3 }} name={t("overall")} stroke="var(--primary)" strokeWidth={3} type="monotone" />
              {chart.categories.map((category, index) =>
                visibleCategories.has(category.code) ? (
                  <Line connectNulls={false} dataKey={`category:${category.code}`} dot={{ r: points.length === 1 ? 4 : 2 }} key={category.code} name={category.name} stroke={CATEGORY_COLORS[index % CATEGORY_COLORS.length]} strokeWidth={1.75} type="monotone" />
                ) : null,
              )}
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
      {history.points.length === 1 && <p className="mt-4 text-sm text-muted-foreground">{t("single_point")}</p>}
    </div>
  );
}

function LegendItem({ color, label, strong = false }: { color: string; label: string; strong?: boolean }) {
  return <span className={strong ? "font-semibold text-foreground" : ""}><span className="mr-1.5 inline-block h-0.5 w-5 align-middle" style={{ backgroundColor: color }} />{label}</span>;
}

function ScoreTooltip({ active, payload, categories, locale, overallLabel }: { active?: boolean; payload?: Array<{ dataKey?: string; value?: number; color?: string; payload?: ScoreChartPoint }>; categories: ScoreSeries[]; locale: string; overallLabel: string }) {
  if (!active || !payload?.length || !payload[0]?.payload) return null;
  const point = payload[0].payload;
  const categoryNames = new Map(categories.map((category) => [`category:${category.code}`, category.name]));
  return (
    <div className="max-w-72 rounded-lg border bg-popover p-3 text-xs text-popover-foreground shadow-lg">
      <p className="font-semibold">{new Intl.DateTimeFormat(locale, { dateStyle: "medium", timeStyle: "short" }).format(new Date(point.analysisAt))}</p>
      <div className="mt-2 space-y-1.5">
        {payload.map((entry) => <div className="flex justify-between gap-6" key={entry.dataKey}><span><span className="mr-1.5 inline-block h-2 w-2 rounded-full" style={{ backgroundColor: entry.color }} />{entry.dataKey === "overall" ? overallLabel : categoryNames.get(String(entry.dataKey))}</span><strong>{Number(entry.value).toFixed(1)}</strong></div>)}
      </div>
    </div>
  );
}
