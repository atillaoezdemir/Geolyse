"use client";

import Link from "next/link";
import { Activity, Bot, FileText, Globe, Link2 } from "lucide-react";
import { useParams } from "next/navigation";

import { ResourceState, formatTimestamp } from "@/components/project/resource-state";
import { ScoreHistoryChart } from "@/components/dashboard/score-history-chart";
import { useProjectAnalysis, useProjects, useProjectScoreHistory } from "@/hooks/use-project-data";

export default function DashboardPage() {
  const { locale } = useParams<{ locale: string }>();
  const projects = useProjects();
  const projectId = projects.data?.[0]?.id;
  const analysis = useProjectAnalysis(projectId);
  const scoreHistory = useProjectScoreHistory(projectId);
  const loading = projects.isLoading || (Boolean(projectId) && analysis.isLoading);
  const error = projects.error ?? analysis.error;

  if (loading || error || !analysis.data) {
    return (
      <ResourceState
        loading={loading}
        error={error}
        empty={!loading && !error && !projectId}
        onRetry={() => { projects.reload(); analysis.reload(); }}
      />
    );
  }

  const data = analysis.data;
  const run = data.latest_run;
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm text-muted-foreground">Project analysis</p>
          <h1 className="mt-1 text-3xl font-bold">{data.project.name}</h1>
          <p className="mt-1 text-muted-foreground">{data.project.domain}</p>
        </div>
        <Link className="rounded-md bg-primary px-4 py-2 text-sm text-primary-foreground" href={`/${locale}/projects/${data.project.id}/overview`}>
          Open project
        </Link>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Metric icon={Link2} label="Crawled URLs" value={`${data.urls.done} / ${data.urls.total}`} />
        <Metric icon={FileText} label="Parsed PDFs" value={`${data.pdfs.parsed} / ${data.pdfs.total}`} />
        <Metric icon={Bot} label="Evaluated pages" value={String(data.evaluations.evaluated_pages)} />
        <Metric icon={Activity} label="Latest run" value={run?.status ?? "Not started"} />
      </div>

      <ScoreHistoryChart
        error={scoreHistory.error}
        history={scoreHistory.data}
        loading={scoreHistory.isLoading}
        onRetry={scoreHistory.reload}
      />

      <section className="border-t pt-6">
        <h2 className="text-lg font-semibold">Latest persisted activity</h2>
        <dl className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Detail label="Current stage" value={run?.current_stage ?? "Not available"} />
          <Detail label="Provider / model" value={run?.provider ? `${run.provider} / ${run.model ?? "unknown"}` : "Not available"} />
          <Detail label="Last page crawl" value={formatTimestamp(data.last_crawled_at)} />
          <Detail label="Last PDF fetch" value={formatTimestamp(data.last_pdf_fetched_at)} />
        </dl>
      </section>
    </div>
  );
}

function Metric({ icon: Icon, label, value }: { icon: typeof Globe; label: string; value: string }) {
  return <div className="rounded-lg border p-5"><Icon size={18} className="text-primary" /><p className="mt-4 text-sm text-muted-foreground">{label}</p><p className="mt-1 text-2xl font-semibold">{value}</p></div>;
}

function Detail({ label, value }: { label: string; value: string }) {
  return <div><dt className="text-xs font-medium uppercase text-muted-foreground">{label}</dt><dd className="mt-1 text-sm">{value}</dd></div>;
}
