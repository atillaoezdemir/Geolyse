import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import PageDetailPage from "./page";

const mocks = vi.hoisted(() => ({
  report: {
    data: {
      page_id: "page-1", url: "https://example.test/page", title: "Example page", h1: null,
      status: "done", last_crawled: null, last_analyzed: null, score: 72, stars: 3.6,
      content_type: "article", summary: null, gaps: [], score_status: "completed", pdf_overview: null,
      page_content_evaluation: null, open_recommendation_count: 1, highest_recommendation_priority: "high",
      content_preview: null, error: null, provider: "gemini", model: "test", started_at: null, finished_at: null,
      recommended_actions: [],
      criteria: [{ criterion_code: "coverage", criterion_name: "Coverage", score: 7, score_max: 10, normalized_score: 70, summary: "Coverage is incomplete.", gaps: ["Missing facts"], recommendations: ["Add facts"] }],
      steps: [{ step_code: "scoreCoverage", criterion_code: "coverage", status: "completed", parse_status: "parsed", score: 7, score_max: 10, prompt_template: "prompt", rendered_prompt: "rendered prompt", raw_response: "raw response", parsed_output: { score: 7 } }],
      linked_pdf_evaluations: [], page_audit: { audit_run_id: "audit-1", status: "completed", audit_version: "v1", declared_language: "en", detected_language: "en", language_confidence: 1, completed_at: null, valid_count: 1, missing_count: 1, not_applicable_count: 0, signals: [{ signal_key: "schema.organization", instance_key: "default", status: "valid", detector: "schema", evidence_excerpt: "Organization found", details: { type: "Organization" } }] },
      score_provenance: { source: "html", overall_score: 72, criteria_score_average: 70, scored_criteria_count: 1, total_criteria_count: 1, explanation: "Uses criterion scores." },
      source_pipeline_run_id: "run-1",
      actions: [{ id: "action-1", source: "Criterion", title: "Coverage", problem: "Missing facts", recommendation: "Add facts", priority: "high", evidence_excerpt: "Coverage is incomplete.", criterion_code: "coverage", step_code: "scoreCoverage" }],
    }, isLoading: false, error: null, reload: vi.fn(),
  },
  runs: {
    data: [{ id: "run-1", pipeline: "project-analysis", status: "SUCCEEDED", current_stage: null, created_at: "2026-09-01T12:00:00Z", started_at: "2026-09-01T12:00:00Z", completed_at: "2026-09-01T12:01:00Z", urls_discovered: 2, urls_processed: 2, pdfs_discovered: 1, pdfs_parsed: 1, pdfs_reused: 0, pages_sent_to_llm: 2, pages_reused: 0, error_count: 0, provider: "gemini", model: "test", prefect_flow_run_id: null, project_id: "project-1", error_type: null, error_message: null, config: {}, result_summary: {}, input_tokens: 0, output_tokens: 0, thinking_tokens: 0, total_tokens: 0, estimated_cost: null, cost_currency: null, root_run_id: null, retry_of_run_id: null, attempt_number: 1, idempotency_key: null, submission_attempts: 0, next_submission_at: null, heartbeat_at: null, last_prefect_state: null, last_prefect_state_at: null, last_reconciled_at: null, reconcile_failures: 0, stale_observations: 0, cancellation_requested_at: null, cancellation_reason: null, failure_code: null, retryable: false, retry_not_before: null, stages: [] }],
    isLoading: false, error: null, reload: vi.fn(),
  },
  useResourceCall: 0,
}));

vi.mock("next/navigation", () => ({ useParams: () => ({ id: "project-1", pageId: "page-1", locale: "en" }) }));
vi.mock("next-intl", () => ({ useTranslations: () => (key: string) => key }));
vi.mock("@/hooks/use-resource", () => ({ useResource: () => { mocks.useResourceCall += 1; return mocks.useResourceCall % 2 ? mocks.report : mocks.runs; } }));
vi.mock("@/api/reports", () => ({ getProjectReportPageDetail: vi.fn(), getProjectReportPdfDetail: vi.fn() }));
vi.mock("@/api/pipelines", () => ({ listProjectPipelineRuns: vi.fn() }));

class MockIntersectionObserver {
  observe = vi.fn();
  unobserve = vi.fn();
  disconnect = vi.fn();
}

describe("PageDetailPage", () => {
  beforeEach(() => {
    mocks.useResourceCall = 0;
    window.IntersectionObserver = MockIntersectionObserver as unknown as typeof IntersectionObserver;
  });
  afterEach(cleanup);

  it("renders sticky section links and opens a single evidence dialog", async () => {
    render(<PageDetailPage />);
    expect(screen.getByRole("navigation", { name: "section_navigation" })).toBeDefined();
    expect(screen.getByRole("link", { name: "pipeline_section" }).getAttribute("href")).toBe("#pipeline");

    await userEvent.click(screen.getAllByRole("button", { name: "view_evidence" })[0]);
    expect(screen.getByRole("dialog")).toBeDefined();
    expect(screen.getByText("evidence_summary")).toBeDefined();

    await userEvent.keyboard("{Escape}");
    expect(screen.queryByRole("dialog")).toBeNull();
  });
});
