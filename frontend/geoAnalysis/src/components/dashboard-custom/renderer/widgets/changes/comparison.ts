import type { HistoricalScorePoint, ProjectDashboardAnalytics } from "@/api/types";

export type ComparisonMode = "previous" | "baseline" | "all";

export type HistoricalComparison = {
  points: HistoricalScorePoint[];
  current: HistoricalScorePoint | null;
  target: HistoricalScorePoint | null;
  baseline: HistoricalScorePoint | null;
  previous: HistoricalScorePoint | null;
};

export function getHistoricalComparison(
  history: { points: HistoricalScorePoint[] } | null | undefined,
  mode: ComparisonMode,
): HistoricalComparison {
  const points = (history?.points ?? [])
    .filter((point) => point.overall_score !== null)
    .slice()
    .sort((left, right) => new Date(left.analysis_at).getTime() - new Date(right.analysis_at).getTime());
  const current = points.at(-1) ?? null;
  const baseline = points[0] ?? null;
  const previous = points.length > 1 ? points.at(-2) ?? null : baseline;

  return {
    points,
    current,
    // "All runs" keeps the detailed widgets anchored to the first measurable
    // run while the timeline renders every run. This gives every comparison a
    // concrete, stable reference instead of silently falling back to "previous".
    target: mode === "previous" ? previous : baseline,
    baseline,
    previous,
  };
}

export function getScore(
  point: HistoricalScorePoint | null,
  analytics: ProjectDashboardAnalytics | null,
  kind: "current" | "target",
): number | null {
  if (point?.overall_score !== null && point?.overall_score !== undefined) {
    return point.overall_score;
  }

  return kind === "current" ? analytics?.current_score ?? null : analytics?.previous_score ?? null;
}

export function categoryScoreMap(point: HistoricalScorePoint | null): Map<string, number> {
  const scores = new Map<string, number>();
  for (const category of point?.categories ?? []) {
    if (!Number.isFinite(category.score)) continue;
    scores.set(category.code.toLowerCase(), category.score);
    scores.set(category.name.toLowerCase(), category.score);
  }
  return scores;
}

export function scoreForCriterion(
  scores: Map<string, number>,
  canonicalCode: string,
): number | null {
  const aliases: Record<string, string[]> = {
    direct_information_coverage: ["coverage", "direct information coverage"],
    unique_reference_content: ["evidence", "unique reference content"],
    logical_correctness: ["coherence", "logical correctness"],
    contextual_integrity: ["clarity", "contextual integrity"],
    authority_signal: ["authority", "authority signal"],
    citation_capability: ["citation", "citation capability"],
  };

  for (const key of [canonicalCode, ...(aliases[canonicalCode] ?? [])]) {
    const value = scores.get(key);
    if (value !== undefined) return Math.round(value * 10) / 10;
  }
  return null;
}
