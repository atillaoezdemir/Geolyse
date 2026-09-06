import { renderHook } from "@testing-library/react";
import { describe, expect, it, vi, beforeEach } from "vitest";
import { useCopilotProjectContext } from "./use-copilot-project-context";

let currentPathname: string | null = "/en/dashboard";

vi.mock("next/navigation", () => ({
  usePathname: () => currentPathname,
}));

vi.mock("@/hooks/use-project-data", () => ({
  useProjects: () => ({
    data: [
      { id: "proj-1", name: "Alpha Project" },
      { id: "proj-2", name: "Beta Project" },
    ],
  }),
}));

describe("useCopilotProjectContext", () => {
  beforeEach(() => {
    currentPathname = "/en/dashboard";
  });

  it("handles null pathname gracefully", () => {
    currentPathname = null;
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current).toEqual({
      locale: "en",
      scope: "global",
      projectId: null,
      projectName: null,
      screenType: "general",
      screenParam: null,
      screenTitle: "General",
    });
  });

  it("parses /dashboard route", () => {
    currentPathname = "/en/dashboard";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("dashboard");
    expect(result.current.screenTitle).toBe("Dashboard");
    expect(result.current.scope).toBe("global");
    expect(result.current.projectId).toBeNull();
  });

  it("parses /benchmarks route", () => {
    currentPathname = "/de/benchmarks";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("benchmarks");
    expect(result.current.screenTitle).toBe("Benchmarks");
    expect(result.current.locale).toBe("de");
    expect(result.current.scope).toBe("global");
  });

  it("passes a benchmark identifier only for its detail screen", () => {
    currentPathname = "/de/benchmarks/cluster-1";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("benchmarks");
    expect(result.current.screenParam).toBe("cluster-1");
  });

  it("parses /projects as the global projects screen", () => {
    currentPathname = "/en/projects";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("projects");
    expect(result.current.screenTitle).toBe("Projects");
    expect(result.current.scope).toBe("global");
  });

  it("parses /projects/[id]/overview", () => {
    currentPathname = "/en/projects/proj-1/overview";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("overview");
    expect(result.current.screenTitle).toBe("Project Overview");
    expect(result.current.projectId).toBe("proj-1");
    expect(result.current.projectName).toBe("Alpha Project");
    expect(result.current.scope).toBe("project");
  });

  it("parses /projects/[id]/geo-score", () => {
    currentPathname = "/projects/proj-2/geo-score";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("geo_score");
    expect(result.current.screenTitle).toBe("GEO Score");
    expect(result.current.projectId).toBe("proj-2");
    expect(result.current.projectName).toBe("Beta Project");
  });

  it("parses /projects/[id]/recommendations", () => {
    currentPathname = "/en/projects/proj-1/recommendations";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("recommendations");
    expect(result.current.screenTitle).toBe("Recommendations");
  });

  it("parses /projects/[id]/research/pages/[pageId]", () => {
    currentPathname = "/en/projects/proj-1/research/pages/page-99";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("research_page");
    expect(result.current.screenParam).toBe("page-99");
    expect(result.current.screenTitle).toBe("Page Audit");
  });

  it("parses /projects/[id]/research/pdfs/[pdfId]", () => {
    currentPathname = "/en/projects/proj-1/research/pdfs/pdf-101";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("research_pdf");
    expect(result.current.screenParam).toBe("pdf-101");
    expect(result.current.screenTitle).toBe("PDF Audit");
  });

  it("parses /projects/[id]/research overview", () => {
    currentPathname = "/en/projects/proj-1/research";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("research_overview");
    expect(result.current.screenParam).toBeNull();
    expect(result.current.screenTitle).toBe("Research & Pages");
  });

  it("parses /projects/[id]/keywords", () => {
    currentPathname = "/en/projects/proj-1/keywords";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("keywords");
    expect(result.current.screenTitle).toBe("Keywords & AI Visibility");
  });

  it("parses /projects/[id]/ai-engines", () => {
    currentPathname = "/en/projects/proj-1/ai-engines";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("ai_engines");
    expect(result.current.screenTitle).toBe("AI Engines");
  });

  it("parses /projects/[id]/geo-insights", () => {
    currentPathname = "/en/projects/proj-1/geo-insights";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("geo_insights");
    expect(result.current.screenTitle).toBe("GEO Insights");
  });

  it("parses /projects/[id]/history", () => {
    currentPathname = "/en/projects/proj-1/history";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("history");
    expect(result.current.screenTitle).toBe("Analysis History");
  });

  it("parses /projects/[id]/reports", () => {
    currentPathname = "/en/projects/proj-1/reports";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("reports");
    expect(result.current.screenTitle).toBe("Reports");
  });

  it("parses /projects/[id]/settings", () => {
    currentPathname = "/en/projects/proj-1/settings";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("settings");
    expect(result.current.screenTitle).toBe("Project Settings");
  });

  it("parses /projects/new as general and null projectId", () => {
    currentPathname = "/en/projects/new";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("general");
    expect(result.current.screenTitle).toBe("General");
    expect(result.current.projectId).toBeNull();
  });

  it("defaults unknown route to general", () => {
    currentPathname = "/en/unknown-page";
    const { result } = renderHook(() => useCopilotProjectContext());
    expect(result.current.screenType).toBe("general");
    expect(result.current.screenTitle).toBe("General");
  });
});
