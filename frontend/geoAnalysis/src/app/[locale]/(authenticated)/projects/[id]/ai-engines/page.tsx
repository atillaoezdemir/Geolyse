"use client";

import { Bot } from "lucide-react";
import { useParams } from "next/navigation";

import { ResourceState } from "@/components/project/resource-state";
import { useProjectAnalysis } from "@/hooks/use-project-data";

export default function AiEnginesPage() {
  const { id } = useParams<{ id: string }>();
  const analysis = useProjectAnalysis(id);
  if (analysis.isLoading || analysis.error || !analysis.data) return <ResourceState loading={analysis.isLoading} error={analysis.error} onRetry={analysis.reload} />;
  const run = analysis.data.latest_run;
  return <div className="space-y-6"><div><h1 className="text-3xl font-bold">AI engine activity</h1><p className="mt-1 text-muted-foreground">Provider information persisted by the latest pipeline run.</p></div>
    {!run?.provider ? <ResourceState loading={false} error={null} empty /> : <section className="rounded-lg border p-6"><Bot size={20} className="text-primary" /><h2 className="mt-4 text-xl font-semibold">{run.provider}</h2><p className="mt-1 text-sm text-muted-foreground">Model: {run.model ?? "Not recorded"}</p><dl className="mt-6 grid gap-4 sm:grid-cols-3"><Metric label="Pages sent" value={run.pages_sent_to_llm} /><Metric label="Run status" value={run.status} /><Metric label="Errors" value={run.error_count} /></dl></section>}
  </div>;
}
function Metric({ label, value }: { label: string; value: string | number }) { return <div><dt className="text-xs uppercase text-muted-foreground">{label}</dt><dd className="mt-1 text-lg font-semibold">{value}</dd></div>; }
