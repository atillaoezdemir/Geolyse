"use client";

import { Search } from "lucide-react";
import { useParams } from "next/navigation";

import { ResourceState } from "@/components/project/resource-state";
import { useProjectAnalysis } from "@/hooks/use-project-data";

export default function KeywordsPage() {
  const { id } = useParams<{ id: string }>();
  const analysis = useProjectAnalysis(id);
  if (analysis.isLoading || analysis.error || !analysis.data) return <ResourceState loading={analysis.isLoading} error={analysis.error} onRetry={analysis.reload} />;
  const keywords = analysis.data.project.keywords;
  return <div className="space-y-6"><div><h1 className="text-3xl font-bold">Project keywords</h1><p className="mt-1 text-muted-foreground">Keywords stored in the project configuration.</p></div>
    {!keywords.length ? <ResourceState loading={false} error={null} empty /> : <ul className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">{keywords.map((keyword) => <li key={keyword} className="flex items-center gap-3 rounded-lg border p-4"><Search size={16} className="text-primary" /><span>{keyword}</span></li>)}</ul>}
  </div>;
}
