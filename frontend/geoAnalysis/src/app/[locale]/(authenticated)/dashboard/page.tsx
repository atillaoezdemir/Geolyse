import { Clock3, FileText, Globe, RefreshCcw, TrendingUp } from "lucide-react";
import { getTranslations } from "next-intl/server";
import ThwsScoreFlowChart from "@/components/dashboard/thws-score-flow-chart";
import MeetingNotes from "@/components/dashboard/meeting-notes";
import {
  openPoints,
  scoreHistory,
  trackedProject,
} from "@/lib/mock-project";

export default async function DashboardPage() {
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
          <h1 className="mt-1 text-4xl font-bold tracking-tight text-foreground">{tThws("dashboard_title")}</h1>
          <p className="mt-2 max-w-2xl text-muted-foreground">
            {tThws("dashboard_subtitle")}
          </p>
        </div>
        <div className="flex flex-wrap gap-3">
          <button
            type="button"
            className="inline-flex items-center gap-2 rounded-xl bg-primary px-4 py-2 text-sm font-medium text-primary-foreground transition-all hover:bg-primary/90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50 active:scale-95"
          >
            <RefreshCcw size={16} />
            {tThws("recalculate_scores")}
          </button>
          <button
            type="button"
            className="inline-flex items-center gap-2 rounded-xl border border-border bg-background px-4 py-2 text-sm font-medium text-foreground transition-all hover:border-primary/50 hover:bg-muted focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/50 active:scale-95"
          >
            <FileText size={16} />
            {tThws("generate_reports")}
          </button>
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
            <span className="text-sm">{tThws("recent_activity")}</span>
          </div>
          <div className="mt-4 space-y-3">
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">{tThws("last_score_calculation")}</p>
              <p className="mt-1 text-sm font-bold text-foreground">{trackedProject.lastScan}</p>
            </div>
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">{tThws("last_report_generation")}</p>
              <p className="mt-1 text-sm font-bold text-foreground">{trackedProject.lastReport}</p>
            </div>
          </div>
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
          <MeetingNotes notes={openPoints.map((point) => tData(`open_points.${point}`))} />
        </div>
      </div>

      <section className="rounded-3xl border border-border bg-background p-6">
        <div className="flex flex-col gap-2 md:flex-row md:items-end md:justify-between">
          <div className="flex items-start gap-3">
            <FileText size={18} className="mt-1 text-primary" />
            <div>
              <h2 className="text-xl font-semibold text-foreground">{tThws("score_report_status_title")}</h2>
              <p className="mt-1 text-sm text-muted-foreground">{tThws("score_report_status_subtitle")}</p>
            </div>
          </div>
        </div>

        <div className="mt-6 grid gap-4 md:grid-cols-2">
          <ProcessStatusCard
            title={tThws("score_calculation")}
            status={tThws("status_calculating")}
            statusTone="active"
            scheduleLabel={tThws("estimated_result")}
            scheduleValue={tData("reports.meeting_summary.eta")}
            lastCalculated={trackedProject.lastScan}
            lastCalculatedLabel={tThws("last_calculated")}
            note={tThws("score_process_note")}
          />
          <ProcessStatusCard
            title={tThws("report_generation")}
            status={tData("reports.weekly_summary.status")}
            statusTone="neutral"
            scheduleLabel={tThws("planned_for")}
            scheduleValue={tData("reports.weekly_summary.eta")}
            lastCalculated={trackedProject.lastScan}
            lastCalculatedLabel={tThws("last_calculated")}
            note={tThws("report_process_note")}
          />
        </div>
      </section>

    </div>
  );
}

function ProcessStatusCard({
  title,
  status,
  statusTone,
  scheduleLabel,
  scheduleValue,
  lastCalculated,
  lastCalculatedLabel,
  note,
}: {
  title: string;
  status: string;
  statusTone: "active" | "neutral";
  scheduleLabel: string;
  scheduleValue: string;
  lastCalculated: string;
  lastCalculatedLabel: string;
  note: string;
}) {
  return (
    <div className="flex h-full flex-col rounded-2xl border border-border/70 bg-muted/20 p-5">
      <div className="flex items-center justify-between gap-3">
        <h3 className="text-base font-semibold text-foreground">{title}</h3>
        <span className="inline-flex items-center gap-2 rounded-full bg-primary/10 px-3 py-1 text-xs font-medium text-primary">
          <span className={statusTone === "active" ? "size-2 rounded-full bg-primary" : "size-2 rounded-full bg-muted-foreground"} />
          {status}
        </span>
      </div>
      <p className="mt-3 min-h-10 text-sm leading-5 text-muted-foreground">{note}</p>
      <div className="mt-auto grid grid-cols-2 gap-4 border-t border-border/60 pt-5">
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">{scheduleLabel}</p>
          <p className="mt-1 text-xs font-medium text-foreground">{scheduleValue}</p>
        </div>
        <div>
          <p className="text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">{lastCalculatedLabel}</p>
          <p className="mt-1 text-xs font-medium text-foreground">{lastCalculated}</p>
        </div>
      </div>
    </div>
  );
}
