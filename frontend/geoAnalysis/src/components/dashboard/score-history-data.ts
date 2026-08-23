import type { ProjectScoreHistory } from "@/api/types";

export type HistoryRange = "30d" | "90d" | "365d" | "all";

export interface ScoreSeries {
  code: string;
  name: string;
}

export interface ScoreChartPoint {
  analysisAt: string;
  evaluationRunId: string;
  pipelineRunId: string | null;
  overall: number | null;
  [categoryKey: `category:${string}`]: number | string | null;
}

export function toScoreChartData(history: ProjectScoreHistory): {
  categories: ScoreSeries[];
  points: ScoreChartPoint[];
} {
  const categories = new Map<string, string>();
  for (const point of history.points) {
    for (const category of point.categories) categories.set(category.code, category.name);
  }

  return {
    categories: Array.from(categories, ([code, name]) => ({ code, name })),
    points: history.points.map((point) => {
      const chartPoint: ScoreChartPoint = {
        analysisAt: point.analysis_at,
        evaluationRunId: point.evaluation_run_id,
        pipelineRunId: point.pipeline_run_id,
        overall: point.overall_score,
      };
      for (const category of point.categories) {
        chartPoint[`category:${category.code}`] = category.score;
      }
      return chartPoint;
    }),
  };
}

export function filterScoreChartData(
  points: ScoreChartPoint[],
  range: HistoryRange,
  now = new Date(),
): ScoreChartPoint[] {
  if (range === "all") return points;
  const days = range === "30d" ? 30 : range === "90d" ? 90 : 365;
  const cutoff = now.getTime() - days * 24 * 60 * 60 * 1000;
  return points.filter((point) => new Date(point.analysisAt).getTime() >= cutoff);
}
