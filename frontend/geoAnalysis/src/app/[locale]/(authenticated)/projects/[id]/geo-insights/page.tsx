"use client";

import { Map } from "lucide-react";
import { useParams } from "next/navigation";

import { ResourceState } from "@/components/project/resource-state";
import { useProjectAnalysis } from "@/hooks/use-project-data";

export default function GeoInsightsPage() {
  const { id } = useParams<{ id: string }>();
  const analysis = useProjectAnalysis(id);
  if (analysis.isLoading || analysis.error || !analysis.data) return <ResourceState loading={analysis.isLoading} error={analysis.error} onRetry={analysis.reload} />;
  return <div className="space-y-6"><div><h1 className="text-3xl font-bold">Geographic insights</h1><p className="mt-1 text-muted-foreground">{analysis.data.project.name}</p></div><section className="rounded-lg border border-dashed p-8 text-center"><Map className="mx-auto text-muted-foreground" size={24} /><h2 className="mt-4 font-semibold">No geographic dataset available</h2><p className="mx-auto mt-2 max-w-xl text-sm text-muted-foreground">The backend does not currently persist language or regional visibility metrics. Prototype values have been removed to avoid presenting estimates as measured results.</p></section></div>;
}
