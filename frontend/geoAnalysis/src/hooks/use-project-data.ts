"use client";

import { useCallback } from "react";

import {
  getProjectAnalysisSummary,
  getProjectReportSummary,
  getProjectScoreHistory,
  listProjects,
} from "@/api/projects";
import type {
  Project,
  ProjectAnalysisSummary,
  ProjectReportSummary,
  ProjectScoreHistory,
} from "@/api/types";

import { useResource, type AsyncResource as ResourceState } from "@/hooks/use-resource";

export type { ResourceState };

export function useProjects(): ResourceState<Project[]> {
  const loader = useCallback(() => listProjects(), []);
  return useResource(loader, true, "projects-list");
}

export function useProjectAnalysis(projectId: string | undefined): ResourceState<ProjectAnalysisSummary> {
  const loader = useCallback(() => {
    if (!projectId) return Promise.reject(new Error("Project ID is missing"));
    return getProjectAnalysisSummary(projectId);
  }, [projectId]);
  return useResource(loader, Boolean(projectId), projectId ? `project-analysis-${projectId}` : undefined);
}

export function useProjectReport(projectId: string | undefined): ResourceState<ProjectReportSummary> {
  const loader = useCallback(() => {
    if (!projectId) return Promise.reject(new Error("Project ID is missing"));
    return getProjectReportSummary(projectId);
  }, [projectId]);
  return useResource(loader, Boolean(projectId), projectId ? `project-report-${projectId}` : undefined);
}

export function useProjectScoreHistory(
  projectId: string | undefined,
): ResourceState<ProjectScoreHistory> {
  const loader = useCallback(() => {
    if (!projectId) return Promise.reject(new Error("Project ID is missing"));
    return getProjectScoreHistory(projectId);
  }, [projectId]);
  return useResource(loader, Boolean(projectId), projectId ? `project-score-history-${projectId}` : undefined);
}
