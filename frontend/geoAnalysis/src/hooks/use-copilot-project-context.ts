"use client";

import { useMemo } from "react";
import { usePathname } from "next/navigation";
import { useProjects } from "@/hooks/use-project-data";

export type CopilotScope = "global" | "project";

export type ScreenContextType =
  | "overview"
  | "geo_score"
  | "recommendations"
  | "research_page"
  | "research_pdf"
  | "research_overview"
  | "keywords"
  | "ai_engines"
  | "geo_insights"
  | "history"
  | "reports"
  | "settings"
  | "benchmarks"
  | "projects"
  | "dashboard"
  | "general";

export interface CopilotProjectContext {
  locale: string;
  scope: CopilotScope;
  projectId: string | null;
  projectName: string | null;
  screenType: ScreenContextType;
  screenParam: string | null;
  screenTitle: string;
}

export function useCopilotProjectContext(): CopilotProjectContext {
  const pathname = usePathname();
  const { data: projects } = useProjects();

  return useMemo(() => {
    if (!pathname) {
      return {
        locale: "en",
        scope: "global",
        projectId: null,
        projectName: null,
        screenType: "general",
        screenParam: null,
        screenTitle: "General",
      };
    }

    // Expected path structure: /[locale]/...
    const rawSegments = pathname.split("/").filter(Boolean);
    if (rawSegments.length === 0) {
      return {
        locale: "en",
        scope: "global",
        projectId: null,
        projectName: null,
        screenType: "general",
        screenParam: null,
        screenTitle: "General",
      };
    }

    const hasLocalePrefix =
      rawSegments[0] !== "projects" &&
      rawSegments[0] !== "benchmarks" &&
      rawSegments[0] !== "dashboard";

    const locale = hasLocalePrefix ? (rawSegments[0] || "en") : "en";
    const segments = hasLocalePrefix ? rawSegments.slice(1) : rawSegments;

    let projectId: string | null = null;
    let screenType: ScreenContextType = "general";
    let screenParam: string | null = null;
    let screenTitle = "General";

    if (segments[0] === "projects") {
      if (segments[1] && segments[1] !== "new") {
        projectId = segments[1];
        const subRoute = segments[2];

        switch (subRoute) {
          case "overview":
            screenType = "overview";
            screenTitle = "Project Overview";
            break;
          case "geo-score":
            screenType = "geo_score";
            screenTitle = "GEO Score";
            break;
          case "recommendations":
            screenType = "recommendations";
            screenTitle = "Recommendations";
            break;
          case "research":
            if (segments[3] === "pages" && segments[4]) {
              screenType = "research_page";
              screenParam = segments[4];
              screenTitle = "Page Audit";
            } else if (segments[3] === "pdfs" && segments[4]) {
              screenType = "research_pdf";
              screenParam = segments[4];
              screenTitle = "PDF Audit";
            } else {
              screenType = "research_overview";
              screenTitle = "Research & Pages";
            }
            break;
          case "keywords":
            screenType = "keywords";
            screenTitle = "Keywords & AI Visibility";
            break;
          case "ai-engines":
            screenType = "ai_engines";
            screenTitle = "AI Engines";
            break;
          case "geo-insights":
            screenType = "geo_insights";
            screenTitle = "GEO Insights";
            break;
          case "history":
            screenType = "history";
            screenTitle = "Analysis History";
            break;
          case "reports":
            screenType = "reports";
            screenTitle = "Reports";
            break;
          case "settings":
            screenType = "settings";
            screenTitle = "Project Settings";
            break;
          default:
            screenType = "general";
            screenTitle = "General";
            break;
        }
      } else if (!segments[1]) {
        screenType = "projects";
        screenTitle = "Projects";
      }
    } else if (segments[0] === "benchmarks") {
      screenType = "benchmarks";
      screenTitle = "Benchmarks";
      if (segments[1] && segments[1] !== "new") {
        screenParam = segments[1];
      }
    } else if (segments[0] === "dashboard") {
      screenType = "dashboard";
      screenTitle = "Dashboard";
    }

    const scope: CopilotScope = projectId ? "project" : "global";
    const project = projectId && projects ? projects.find((p) => p.id === projectId) : null;
    const projectName = project ? project.name : null;

    return {
      locale,
      scope,
      projectId,
      projectName,
      screenType,
      screenParam,
      screenTitle,
    };
  }, [pathname, projects]);
}
