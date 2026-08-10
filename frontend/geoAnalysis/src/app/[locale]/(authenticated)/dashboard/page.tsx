import Link from "next/link";
import { Clock3, FileText, Globe, TrendingUp } from "lucide-react";
import { getTranslations } from "next-intl/server";
import ThwsScoreFlowChart from "@/components/dashboard/thws-score-flow-chart";
import {
  openPoints,
  reportRequests,
  scoreHistory,
  trackedProject,
} from "@/lib/mock-project";

export default async function DashboardPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  const tThws = await getTranslations("thws");
  const tData = await getTranslations("thws_data");
  const delta = trackedProject.currentScore - trackedProject.previousScore;
  const scoreFlowData = scoreHistory.map((item) => ({
    label: tData(`days.${item.id}`),
    score: item.score,
  }));
  const averageScore = Math.round(
    scoreHistory.reduce((total, item) => total + item.score, 0) / scoreHistory.length
  );
  const bestDay = scoreHistory.reduce((best, item) => (item.score > best.score ? item : best));
  const weeklyRange =
    Math.max(...scoreHistory.map((item) => item.score)) -
    Math.min(...scoreHistory.map((item) => item.score));

  return (
    <div className="space-y-8">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <p className="text-sm font-medium text-primary">{tThws("dashboard_badge")}</p>
          <h1 className="mt-1 text-4xl font-bold tracking-tight text-foreground">{tThws("dashboard_title")}</h1>
          <p className="mt-2 max-w-2xl text-muted-foreground">
            {tThws("dashboard_subtitle")}
          </p>
        </div>
        <div className="flex flex-wrap gap-3">
          <Link
            href={`/${locale}/projects/${trackedProject.id}/overview`}
            className="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90"
          >
            {tThws("open_detail")}
          </Link>
          <Link
            href={`/${locale}/recommendations`}
            className="rounded-xl border border-border px-4 py-2 text-sm font-medium text-foreground transition-colors hover:bg-muted"
          >
            {tThws("request_report")}
          </Link>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <div className="rounded-3xl border border-border bg-background p-6">
          <div className="flex items-center gap-3 text-muted-foreground">
            <Globe size={18} />
            <span className="text-sm">{tThws("tracked_site")}</span>
          </div>
          <p className="mt-4 text-2xl font-bold text-foreground">{trackedProject.domain}</p>
          <p className="mt-1 text-sm text-muted-foreground">{trackedProject.name}</p>
        </div>
        <div className="rounded-3xl border border-border bg-background p-6">
          <div className="flex items-center gap-3 text-muted-foreground">
            <TrendingUp size={18} />
            <span className="text-sm">{tThws("current_score")}</span>
          </div>
          <p className="mt-4 text-3xl font-bold text-foreground">%{trackedProject.currentScore}</p>
          <p className="mt-1 text-sm text-primary">{tThws("score_delta", { delta })}</p>
        </div>
        <div className="rounded-3xl border border-border bg-background p-6">
          <div className="flex items-center gap-3 text-muted-foreground">
            <Clock3 size={18} />
            <span className="text-sm">{tThws("next_scan")}</span>
          </div>
          <p className="mt-4 text-2xl font-bold text-foreground">{trackedProject.nextScan}</p>
          <p className="mt-1 text-sm text-muted-foreground">{tThws("demo_note")}</p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <div className="rounded-3xl border border-border bg-background p-6">
          <div className="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
            <div>
              <h2 className="text-xl font-semibold text-foreground">{tThws("score_flow_title")}</h2>
              <p className="mt-1 text-sm text-muted-foreground">{tThws("score_flow_subtitle")}</p>
            </div>
            <div className="grid gap-3 sm:grid-cols-3">
              <div className="rounded-2xl border border-border bg-muted/40 px-4 py-3">
                <p className="text-xs text-muted-foreground">{tThws("score_flow_average")}</p>
                <p className="mt-1 text-lg font-semibold text-foreground">%{averageScore}</p>
              </div>
              <div className="rounded-2xl border border-border bg-muted/40 px-4 py-3">
                <p className="text-xs text-muted-foreground">{tThws("score_flow_best_day")}</p>
                <p className="mt-1 text-sm font-semibold text-foreground">
                  {tData(`days.${bestDay.id}`)} · %{bestDay.score}
                </p>
              </div>
              <div className="rounded-2xl border border-border bg-muted/40 px-4 py-3">
                <p className="text-xs text-muted-foreground">{tThws("score_flow_range")}</p>
                <p className="mt-1 text-lg font-semibold text-foreground">{weeklyRange} pt</p>
              </div>
            </div>
          </div>
          <div className="mt-6 rounded-3xl border border-border/60 bg-muted/30 p-4">
            <ThwsScoreFlowChart data={scoreFlowData} />
          </div>
          <div className="mt-5 grid gap-3 md:grid-cols-5">
            {scoreHistory.map((item) => (
              <div key={item.id} className="rounded-2xl bg-muted px-4 py-3 text-center">
                <p className="text-xs text-muted-foreground">{tData(`days.${item.id}`)}</p>
                <p className="mt-1 text-lg font-semibold text-foreground">%{item.score}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tThws("meeting_focus_title")}</h2>
          <p className="mt-2 text-sm text-muted-foreground">{tThws("meeting_focus_subtitle")}</p>
          <div className="mt-6 space-y-3">
            {openPoints.map((point) => (
              <div key={point} className="rounded-2xl bg-muted px-4 py-3 text-sm text-foreground">
                {tData(`open_points.${point}`)}
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="rounded-3xl border border-border bg-background p-6">
        <div className="flex items-center gap-3">
          <FileText size={18} className="text-primary" />
          <h2 className="text-xl font-semibold text-foreground">{tThws("report_status_title")}</h2>
        </div>
        <div className="mt-6 grid gap-4 md:grid-cols-2">
          {reportRequests.map((report) => (
            <div key={report.id} className="rounded-2xl border border-border p-5">
              <div className="flex items-center justify-between gap-3">
                <p className="font-medium text-foreground">{tData(`reports.${report.id}.title`)}</p>
                <span className="rounded-full bg-primary/10 px-3 py-1 text-xs font-medium text-primary">
                  {tData(`reports.${report.id}.status`)}
                </span>
              </div>
              <p className="mt-3 text-sm text-muted-foreground">{tData(`reports.${report.id}.note`)}</p>
              <p className="mt-4 text-xs text-muted-foreground">
                {tThws("expected_output")}: {tData(`reports.${report.id}.eta`)}
              </p>
            </div>
          ))}
        </div>
      </div>

      <div className="rounded-3xl border border-border bg-background p-6">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <div>
            <h2 className="text-xl font-semibold text-foreground">{tThws("dashboard_detail_teaser_title")}</h2>
            <p className="mt-1 text-sm text-muted-foreground">{tThws("dashboard_detail_teaser_subtitle")}</p>
          </div>
          <Link
            href={`/${locale}/projects/${trackedProject.id}/overview`}
            className="rounded-xl border border-border px-4 py-2 text-sm font-medium text-foreground transition-colors hover:bg-muted"
          >
            {tThws("open_detail")}
          </Link>
        </div>
        <div className="mt-5 grid gap-4 md:grid-cols-3">
          <div className="rounded-2xl bg-muted p-4">
            <p className="text-xs text-muted-foreground">{tThws("detail_teaser_models")}</p>
            <p className="mt-2 text-lg font-semibold text-foreground">4</p>
          </div>
          <div className="rounded-2xl bg-muted p-4">
            <p className="text-xs text-muted-foreground">{tThws("detail_teaser_benchmark")}</p>
            <p className="mt-2 text-lg font-semibold text-foreground">3</p>
          </div>
          <div className="rounded-2xl bg-muted p-4">
            <p className="text-xs text-muted-foreground">{tThws("detail_teaser_focus")}</p>
            <p className="mt-2 text-lg font-semibold text-foreground">3</p>
          </div>
        </div>
        <p className="mt-4 text-sm text-muted-foreground">{tThws("dashboard_detail_teaser_note")}</p>
      </div>
    </div>
  );
}
