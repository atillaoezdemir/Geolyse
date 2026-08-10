import Link from "next/link";
import { FileText, Globe, Scale, Sparkles } from "lucide-react";
import { getTranslations } from "next-intl/server";
import { competitorBenchmarks, llmModels, reportRequests, scoreBreakdown, trackedProject } from "@/lib/mock-project";

export default async function ProjectsPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  const tThws = await getTranslations("thws");
  const tData = await getTranslations("thws_data");
  const bestModel = [...llmModels].sort((a, b) => b.score - a.score)[0];

  return (
    <div className="space-y-8">
      <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <p className="text-sm font-medium text-primary">{tThws("single_project_badge")}</p>
          <h1 className="mt-1 text-4xl font-bold tracking-tight text-foreground">{tThws("tracked_site_title")}</h1>
          <p className="mt-2 max-w-2xl text-muted-foreground">
            {tThws("tracked_site_subtitle")}
          </p>
        </div>
        <Link
          href={`/${locale}/projects/${trackedProject.id}/overview`}
          className="rounded-xl bg-primary px-4 py-2 text-sm font-medium text-primary-foreground transition-opacity hover:opacity-90"
        >
          {tThws("open_detail")}
        </Link>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.4fr_1fr]">
        <div className="rounded-3xl border border-border bg-background p-7">
          <div className="flex items-start justify-between gap-4">
            <div>
              <div className="flex items-center gap-3 text-muted-foreground">
                <Globe size={18} />
                <span className="text-sm">{tThws("active_domain_label")}</span>
              </div>
              <h2 className="mt-4 text-3xl font-bold text-foreground">{trackedProject.domain}</h2>
              <p className="mt-2 text-sm text-muted-foreground">
                {trackedProject.name} - {tData(trackedProject.sectorKey)}
              </p>
            </div>
            <div className="rounded-2xl bg-primary/10 px-4 py-3 text-right">
              <p className="text-xs text-muted-foreground">{tThws("current_score")}</p>
              <p className="mt-1 text-3xl font-bold text-primary">%{trackedProject.currentScore}</p>
            </div>
          </div>

          <div className="mt-8 grid gap-4 md:grid-cols-2">
            {scoreBreakdown.slice(0, 2).map((item) => (
              <div key={item.id} className="rounded-2xl border border-border p-4">
                <div className="flex items-center justify-between gap-3">
                  <p className="font-medium text-foreground">{tData(`score_breakdown.${item.id}.title`)}</p>
                  <span className="text-sm font-medium text-primary">%{item.score}</span>
                </div>
                <p className="mt-2 text-sm text-muted-foreground">{tData(`score_breakdown.${item.id}.note`)}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-3xl border border-border bg-background p-7">
          <div className="flex items-center gap-3 text-muted-foreground">
            <FileText size={18} />
            <span className="text-sm">{tThws("ready_reports")}</span>
          </div>
          <div className="mt-5 space-y-4">
            {reportRequests.map((item) => (
              <div key={item.id} className="rounded-2xl bg-muted p-4">
                <p className="font-medium text-foreground">{tData(`reports.${item.id}.title`)}</p>
                <p className="mt-1 text-sm text-muted-foreground">{tData(`reports.${item.id}.eta`)}</p>
              </div>
            ))}
          </div>
          <Link
            href={`/${locale}/recommendations`}
            className="mt-6 inline-flex rounded-xl border border-border px-4 py-2 text-sm font-medium text-foreground transition-colors hover:bg-muted"
          >
            {tThws("go_to_report_center")}
          </Link>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.1fr_1fr]">
        <div className="rounded-3xl border border-border bg-background p-6">
          <div className="flex items-center gap-3">
            <Sparkles size={18} className="text-primary" />
            <div>
              <h2 className="text-xl font-semibold text-foreground">{tThws("summary_llm_teaser_title")}</h2>
              <p className="text-sm text-muted-foreground">{tThws("summary_llm_teaser_subtitle")}</p>
            </div>
          </div>
          <div className="mt-6 grid gap-4 md:grid-cols-2">
            {llmModels.slice(0, 2).map((model) => (
              <div key={model.id} className="rounded-2xl border border-border p-4">
                <div className="flex items-center justify-between gap-3">
                  <p className="font-medium text-foreground">{tData(`llm_models.${model.id}.name`)}</p>
                  <span className="text-sm font-medium text-primary">%{model.score}</span>
                </div>
                <p className="mt-2 text-sm text-muted-foreground">{tData(`llm_models.${model.id}.summary`)}</p>
              </div>
            ))}
          </div>
          <p className="mt-4 text-sm text-muted-foreground">
            {tThws("best_model_hint", { model: tData(`llm_models.${bestModel.id}.name`) })}
          </p>
        </div>

        <div className="rounded-3xl border border-border bg-background p-6">
          <div className="flex items-center gap-3">
            <Scale size={18} className="text-primary" />
            <div>
              <h2 className="text-xl font-semibold text-foreground">{tThws("summary_benchmark_title")}</h2>
              <p className="text-sm text-muted-foreground">{tThws("summary_benchmark_subtitle")}</p>
            </div>
          </div>
          <div className="mt-6 space-y-3">
            {competitorBenchmarks.slice(0, 3).map((item) => (
              <div key={item.id} className="rounded-2xl border border-border px-4 py-3">
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <p className="font-medium text-foreground">{tData(`competitors.${item.id}.name`)}</p>
                    <p className="text-sm text-muted-foreground">{tData(`competitors.${item.id}.domain`)}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm text-muted-foreground">#{item.rank}</p>
                    <p className="font-semibold text-foreground">%{item.score}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
