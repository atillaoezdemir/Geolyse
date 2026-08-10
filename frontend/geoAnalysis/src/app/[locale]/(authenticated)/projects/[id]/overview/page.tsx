import {
  citationSources,
  competitorBenchmarks,
  llmModels,
  llmResponses,
  openPoints,
  recommendedFocusAreas,
  scoreBreakdown,
  scoreHistory,
  strengths,
  trackedProject,
} from "@/lib/mock-project";
import { getTranslations } from "next-intl/server";
import ThwsScoreFlowChart from "@/components/dashboard/thws-score-flow-chart";

export default async function ProjectOverviewPage() {
  const tThws = await getTranslations("thws");
  const tData = await getTranslations("thws_data");
  const scoreFlowData = scoreHistory.map((item) => ({
    label: tData(`days.${item.id}`),
    score: item.score,
  }));

  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-3">
        <div className="rounded-3xl border border-border bg-background p-6">
          <p className="text-sm text-muted-foreground">{tThws("score_level")}</p>
          <p className="mt-3 text-3xl font-bold text-foreground">%{trackedProject.currentScore}</p>
          <p className="mt-1 text-sm text-primary">{tThws("score_level_note")}</p>
        </div>
        <div className="rounded-3xl border border-border bg-background p-6">
          <p className="text-sm text-muted-foreground">{tThws("next_scan")}</p>
          <p className="mt-3 text-2xl font-bold text-foreground">{trackedProject.nextScan}</p>
          <p className="mt-1 text-sm text-muted-foreground">{tThws("next_scan_note")}</p>
        </div>
        <div className="rounded-3xl border border-border bg-background p-6">
          <p className="text-sm text-muted-foreground">{tThws("report_recipient")}</p>
          <p className="mt-3 text-2xl font-bold text-foreground">{trackedProject.reportContact}</p>
          <p className="mt-1 text-sm text-muted-foreground">{tThws("report_recipient_note")}</p>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_1fr]">
        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tThws("score_distribution")}</h2>
          <div className="mt-6 space-y-4">
            {scoreBreakdown.map((item) => (
              <div key={item.id} className="rounded-2xl border border-border p-4">
                <div className="flex items-center justify-between gap-3">
                  <p className="font-medium text-foreground">{tData(`score_breakdown.${item.id}.title`)}</p>
                  <span className="text-sm font-medium text-primary">%{item.score}</span>
                </div>
                <div className="mt-3 h-2 rounded-full bg-muted">
                  <div className="h-2 rounded-full bg-primary" style={{ width: `${item.score}%` }} />
                </div>
                <p className="mt-3 text-sm text-muted-foreground">{tData(`score_breakdown.${item.id}.note`)}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tThws("meeting_notes")}</h2>
          <div className="mt-6 space-y-3">
            {openPoints.map((point) => (
              <div key={point} className="rounded-2xl bg-muted px-4 py-3 text-sm text-foreground">
                {tData(`open_points.${point}`)}
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_1fr]">
        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tThws("strengths_title")}</h2>
          <div className="mt-5 space-y-3">
            {strengths.map((item) => (
              <div key={item} className="rounded-2xl bg-muted px-4 py-3 text-sm text-foreground">
                {tData(`strengths.${item}`)}
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tThws("weekly_score_summary")}</h2>
          <div className="mt-5 space-y-3">
            {scoreHistory.map((item) => (
              <div key={item.id} className="flex items-center justify-between rounded-2xl border border-border px-4 py-3">
                <span className="text-sm text-foreground">{tData(`days.${item.id}`)}</span>
                <span className="text-sm font-medium text-primary">%{item.score}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.25fr_1fr]">
        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tThws("llm_center_title")}</h2>
          <p className="mt-2 text-sm text-muted-foreground">{tThws("llm_center_subtitle")}</p>
          <div className="mt-6 grid gap-4 md:grid-cols-2">
            {llmModels.map((model) => (
              <div key={model.id} className="rounded-2xl border border-border p-5">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-lg font-semibold text-foreground">{tData(`llm_models.${model.id}.name`)}</p>
                    <p className="mt-1 text-sm text-muted-foreground">{tData(`llm_models.${model.id}.summary`)}</p>
                  </div>
                  <span className="rounded-full bg-primary/10 px-3 py-1 text-xs font-medium text-primary">+{model.delta}</span>
                </div>
                <div className="mt-5 grid grid-cols-3 gap-3">
                  <div className="rounded-2xl bg-muted p-3">
                    <p className="text-xs text-muted-foreground">{tThws("visibility_score")}</p>
                    <p className="mt-1 text-lg font-semibold text-foreground">%{model.score}</p>
                  </div>
                  <div className="rounded-2xl bg-muted p-3">
                    <p className="text-xs text-muted-foreground">{tThws("citation_count")}</p>
                    <p className="mt-1 text-lg font-semibold text-foreground">{model.citations}</p>
                  </div>
                  <div className="rounded-2xl bg-muted p-3">
                    <p className="text-xs text-muted-foreground">{tThws("trust_score")}</p>
                    <p className="mt-1 text-lg font-semibold text-foreground">%{model.trust}</p>
                  </div>
                </div>
                <div className="mt-4 rounded-2xl border border-border px-4 py-3">
                  <p className="text-xs text-muted-foreground">{tThws("answer_tone")}</p>
                  <p className="mt-1 text-sm text-foreground">{tData(`tones.${model.tone}`)}</p>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="space-y-6">
          <div className="rounded-3xl border border-border bg-background p-6">
            <h2 className="text-xl font-semibold text-foreground">{tThws("model_snapshot_title")}</h2>
            <p className="mt-2 text-sm text-muted-foreground">{tThws("model_snapshot_subtitle")}</p>
            <div className="mt-5 space-y-3">
              {llmModels.map((model) => (
                <div key={model.id} className="rounded-2xl border border-border px-4 py-3">
                  <div className="flex items-center justify-between gap-3">
                    <p className="font-medium text-foreground">{tData(`llm_models.${model.id}.name`)}</p>
                    <span className="text-sm font-medium text-primary">%{model.score}</span>
                  </div>
                  <div className="mt-3 h-2 rounded-full bg-muted">
                    <div className="h-2 rounded-full bg-primary" style={{ width: `${model.score}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="rounded-3xl border border-border bg-background p-6">
            <h2 className="text-xl font-semibold text-foreground">{tThws("time_delta_title")}</h2>
            <p className="mt-2 text-sm text-muted-foreground">{tThws("time_delta_subtitle")}</p>
            <div className="mt-4 rounded-3xl border border-border/60 bg-muted/30 p-4">
              <ThwsScoreFlowChart data={scoreFlowData} />
            </div>
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.2fr_1fr]">
        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tThws("answer_comparison_title")}</h2>
          <p className="mt-2 text-sm text-muted-foreground">{tThws("answer_comparison_subtitle")}</p>
          <div className="mt-6 space-y-5">
            {llmResponses.map((response) => (
              <div key={response.id} className="rounded-2xl border border-border p-5">
                <p className="font-medium text-foreground">{tData(`response_questions.${response.questionKey}`)}</p>
                <div className="mt-4 grid gap-4 md:grid-cols-2">
                  {response.answerIds.map((modelId) => (
                    <div key={`${response.id}-${modelId}`} className="rounded-2xl bg-muted p-4">
                      <p className="text-sm font-medium text-foreground">{tData(`llm_models.${modelId}.name`)}</p>
                      <p className="mt-2 text-sm text-muted-foreground">
                        {tData(`llm_answers.${response.id}.${modelId}`)}
                      </p>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tThws("focus_matrix_title")}</h2>
          <p className="mt-2 text-sm text-muted-foreground">{tThws("focus_matrix_subtitle")}</p>
          <div className="mt-6 space-y-3">
            {recommendedFocusAreas.map((item) => (
              <div key={item.id} className="rounded-2xl border border-border p-4">
                <div className="flex items-center justify-between gap-3">
                  <p className="font-medium text-foreground">{tData(`focus_areas.${item.id}.title`)}</p>
                  <span className="rounded-full bg-primary/10 px-3 py-1 text-xs font-medium text-primary">
                    {tData(`impacts.${item.impact}`)}
                  </span>
                </div>
                <p className="mt-2 text-sm text-muted-foreground">{tData(`focus_areas.${item.id}.note`)}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1.1fr_1fr]">
        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tThws("benchmark_ladder_title")}</h2>
          <p className="mt-2 text-sm text-muted-foreground">{tThws("benchmark_ladder_subtitle")}</p>
          <div className="mt-6 space-y-4">
            {competitorBenchmarks.map((item) => (
              <div key={item.id} className="rounded-2xl border border-border p-4">
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <p className="font-medium text-foreground">{tData(`competitors.${item.id}.name`)}</p>
                    <p className="text-sm text-muted-foreground">{tData(`competitors.${item.id}.domain`)}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm text-muted-foreground">#{item.rank}</p>
                    <p className="text-lg font-semibold text-foreground">%{item.score}</p>
                  </div>
                </div>
                <div className="mt-3 h-2 rounded-full bg-muted">
                  <div className="h-2 rounded-full bg-primary" style={{ width: `${item.score}%` }} />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tThws("benchmark_title")}</h2>
          <p className="mt-2 text-sm text-muted-foreground">{tThws("benchmark_subtitle")}</p>
          <div className="mt-6 space-y-4">
            {competitorBenchmarks.map((item) => (
              <div key={`detail-${item.id}`} className="rounded-2xl border border-border p-4">
                <div className="flex items-center justify-between gap-4">
                  <div>
                    <p className="font-medium text-foreground">{tData(`competitors.${item.id}.name`)}</p>
                    <p className="text-sm text-muted-foreground">{tData(`competitors.${item.id}.domain`)}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm text-muted-foreground">{tThws("benchmark_rank")} #{item.rank}</p>
                    <p className="text-xl font-semibold text-foreground">%{item.score}</p>
                  </div>
                </div>
                <div className="mt-4 grid gap-3 md:grid-cols-3">
                  <div className="rounded-2xl bg-muted p-3">
                    <p className="text-xs text-muted-foreground">{tThws("visibility_score")}</p>
                    <p className="mt-1 text-sm font-semibold text-foreground">%{item.llmVisibility}</p>
                  </div>
                  <div className="rounded-2xl bg-muted p-3">
                    <p className="text-xs text-muted-foreground">{tThws("citation_share")}</p>
                    <p className="mt-1 text-sm font-semibold text-foreground">%{item.citationShare}</p>
                  </div>
                  <div className="rounded-2xl bg-muted p-3">
                    <p className="text-xs text-muted-foreground">{tThws("structured_signals")}</p>
                    <p className="mt-1 text-sm font-semibold text-foreground">%{item.structuredSignals}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-[1fr_1fr]">
        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tThws("source_table_title")}</h2>
          <p className="mt-2 text-sm text-muted-foreground">{tThws("source_table_subtitle")}</p>
          <div className="mt-6 space-y-3">
            {citationSources.map((item) => (
              <div key={`${item.id}-${item.modelId}`} className="rounded-2xl border border-border px-4 py-3">
                <div className="flex items-center justify-between gap-3">
                  <div>
                    <p className="font-medium text-foreground">{tData(`sources.${item.id}.title`)}</p>
                    <p className="text-sm text-muted-foreground">{tData(`llm_models.${item.modelId}.name`)}</p>
                  </div>
                  <div className="text-right text-sm">
                    <p className="font-medium text-foreground">{item.citations} {tThws("citations_short")}</p>
                    <p className="text-muted-foreground">%{item.confidence} {tThws("confidence_short")}</p>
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
