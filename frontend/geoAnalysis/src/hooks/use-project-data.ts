"use client";

import { useCallback, useEffect, useState } from "react";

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

interface ResourceState<T> {
  data: T | null;
  isLoading: boolean;
  error: string | null;
  reload: () => void;
}

function useResource<T>(loader: () => Promise<T>, enabled = true): ResourceState<T> {
  const [data, setData] = useState<T | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [version, setVersion] = useState(0);
  const reload = useCallback(() => setVersion((current) => current + 1), []);

  useEffect(() => {
    if (!enabled) {
      setData(null);
      setError(null);
      setIsLoading(false);
      return;
    }
    let active = true;
    setIsLoading(true);
    setError(null);
    loader()
      .then((value) => {
        if (active) setData(value);
      })
      .catch((reason: unknown) => {
        if (active) setError(reason instanceof Error ? reason.message : "Request failed");
      })
      .finally(() => {
        if (active) setIsLoading(false);
      });
    return () => {
      active = false;
    };
  }, [enabled, loader, version]);

  return { data, isLoading, error, reload };
}

export function useProjects(): ResourceState<Project[]> {
  const loader = useCallback(() => listProjects(), []);
  return useResource(loader);
}

export function useProjectAnalysis(projectId: string | undefined): ResourceState<ProjectAnalysisSummary> {
  const loader = useCallback(() => {
    if (!projectId) return Promise.reject(new Error("Project ID is missing"));
    return getProjectAnalysisSummary(projectId);
  }, [projectId]);
  return useResource(loader, Boolean(projectId));
}

export function useProjectReport(projectId: string | undefined): ResourceState<ProjectReportSummary> {
  const loader = useCallback(() => {
    if (!projectId) return Promise.reject(new Error("Project ID is missing"));
    return getProjectReportSummary(projectId);
  }, [projectId]);
  return useResource(loader, Boolean(projectId));
}

export function useProjectScoreHistory(
  projectId: string | undefined,
): ResourceState<ProjectScoreHistory> {
  const loader = useCallback(() => {
    if (!projectId) return Promise.reject(new Error("Project ID is missing"));
    return getProjectScoreHistory(projectId);
  }, [projectId]);
  return useResource(loader, Boolean(projectId));
}
