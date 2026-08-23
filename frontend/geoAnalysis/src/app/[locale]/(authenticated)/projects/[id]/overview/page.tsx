"use client";

import { useParams } from "next/navigation";

import { ResourceState } from "@/components/project/resource-state";
import { useProjectAnalysis } from "@/hooks/use-project-data";

export default function ProjectOverviewPage() {
  const { id } = useParams<{ id: string }>();
  const analysis = useProjectAnalysis(id);
  if (analysis.isLoading || analysis.error || !analysis.data) return <ResourceState loading={analysis.isLoading} error={analysis.error} onRetry={analysis.reload} />;
  const { project, urls, pdfs, evaluations, latest_run: run } = analysis.data;
  return <div className="space-y-6">
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <Metric label="Discovered URLs" value={urls.total} detail={`${urls.done} done, ${urls.failed} failed`} />
      <Metric label="PDF documents" value={pdfs.total} detail={`${pdfs.parsed} parsed, ${pdfs.failed} failed`} />
      <Metric label="Evaluated pages" value={evaluations.evaluated_pages} detail="Persisted LLM evaluations" />
      <Metric label="Pipeline status" value={run?.status ?? "Not started"} detail={run?.current_stage ?? "No active stage"} />
    </div>
    <section className="border-t pt-6"><h2 className="text-lg font-semibold">Crawl configuration</h2><dl className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <Detail label="URL limit" value={project.max_urls} /><Detail label="Depth limit" value={project.max_depth} /><Detail label="PDF limit" value={project.max_pdfs} /><Detail label="Concurrency" value={project.concurrency_limit} /><Detail label="Request timeout" value={`${project.request_timeout}s`} /><Detail label="Retries" value={project.retry_count} /><Detail label="Robots.txt" value={project.respect_robots_txt ? "Respected" : "Disabled"} /><Detail label="Allowed hosts" value={project.allowed_hosts.join(", ")} />
    </dl></section>
    {run && <section className="border-t pt-6"><h2 className="text-lg font-semibold">Latest run metrics</h2><dl className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4"><Detail label="URLs processed" value={run.urls_processed} /><Detail label="PDFs parsed" value={run.pdfs_parsed} /><Detail label="Pages sent to LLM" value={run.pages_sent_to_llm} /><Detail label="Errors" value={run.error_count} /></dl></section>}
  </div>;
}

function Metric({ label, value, detail }: { label: string; value: string | number; detail: string }) { return <div className="rounded-lg border p-5"><p className="text-sm text-muted-foreground">{label}</p><p className="mt-2 text-2xl font-semibold">{value}</p><p className="mt-2 text-xs text-muted-foreground">{detail}</p></div>; }
function Detail({ label, value }: { label: string; value: string | number }) { return <div><dt className="text-xs uppercase text-muted-foreground">{label}</dt><dd className="mt-1 break-words text-sm">{value}</dd></div>; }
