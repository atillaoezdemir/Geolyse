import { describe, expect, it } from "vitest";

import type { HistoricalScorePoint } from "@/api/types";

import { getHistoricalComparison } from "./comparison";

function point(id: string, analysisAt: string, score: number): HistoricalScorePoint {
  return {
    analysis_at: analysisAt,
    evaluation_run_id: id,
    pipeline_run_id: null,
    overall_score: score,
    categories: [],
    page_count: 0,
    score_bands: [],
  };
}

describe("getHistoricalComparison", () => {
  const history = {
    points: [
      point("latest", "2026-09-03T10:00:00Z", 72),
      point("baseline", "2026-07-01T10:00:00Z", 55),
      point("previous", "2026-08-10T10:00:00Z", 68),
    ],
  };

  it("selects the chronologically previous run", () => {
    const comparison = getHistoricalComparison(history, "previous");

    expect(comparison.current?.evaluation_run_id).toBe("latest");
    expect(comparison.target?.evaluation_run_id).toBe("previous");
  });

  it("selects the first run for baseline and all-runs views", () => {
    expect(getHistoricalComparison(history, "baseline").target?.evaluation_run_id).toBe("baseline");
    expect(getHistoricalComparison(history, "all").target?.evaluation_run_id).toBe("baseline");
  });
});
