"use client";

import { ShieldAlert } from "lucide-react";
import { useParams } from "next/navigation";

import { ResourceState } from "@/components/project/resource-state";
import { useProjectReport } from "@/hooks/use-project-data";

export default function GeoScorePage() {
  const { id } = useParams<{ id: string }>();
  const report = useProjectReport(id);
  if (report.isLoading || report.error || !report.data) return <ResourceState loading={report.isLoading} error={report.error} onRetry={report.reload} />;
  const data = report.data;
  return <div className="space-y-6">
    <section className="rounded-lg border p-6"><div className="flex items-start gap-3"><ShieldAlert className="mt-0.5 text-amber-600" size={20} /><div><h2 className="text-lg font-semibold">Overall GEO score unavailable</h2><p className="mt-2 max-w-3xl text-sm text-muted-foreground">The backend does not currently aggregate page criteria into a defensible project score. No placeholder score, star rating, or competitor benchmark is shown.</p></div></div></section>
    <dl className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4"><Metric label="Scored pages" value={data.scored_pages} /><Metric label="Total pages" value={data.total_pages} /><Metric label="Score contract" value={data.score_contract_version} /><Metric label="Aggregation" value={data.aggregation_method} /></dl>
    <section className="border-t pt-6"><h2 className="text-lg font-semibold">Page processing status</h2><dl className="mt-4 grid gap-4 sm:grid-cols-3 lg:grid-cols-6">{Object.entries(data.status_counts).filter(([key]) => key !== "total").map(([key, value]) => <Metric key={key} label={key.replaceAll("_", " ")} value={value} />)}</dl></section>
  </div>;
}

function Metric({ label, value }: { label: string; value: string | number }) { return <div className="rounded-lg border p-4"><dt className="text-xs uppercase text-muted-foreground">{label}</dt><dd className="mt-2 text-xl font-semibold">{value}</dd></div>; }
