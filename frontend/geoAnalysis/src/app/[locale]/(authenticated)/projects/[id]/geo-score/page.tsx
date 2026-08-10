import { competitorBenchmarks, scoreBreakdown, timeComparisons, trackedProject } from "@/lib/mock-project";
import { getTranslations } from "next-intl/server";

export default async function GeoScorePage() {
  const tGeo = await getTranslations("geo_score");
  const tData = await getTranslations("thws_data");
  const strongest = [...scoreBreakdown].sort((a, b) => b.score - a.score)[0];
  const weakest = [...scoreBreakdown].sort((a, b) => a.score - b.score)[0];
  const thwsBenchmark = competitorBenchmarks.find((item) => item.id === "thws");
  const bestBenchmark = competitorBenchmarks[0];

  return (
    <div className="space-y-6">
      <div className="grid gap-4 md:grid-cols-3">
        <div className="rounded-3xl border border-border bg-background p-6">
          <p className="text-sm text-muted-foreground">{tGeo("total_score")}</p>
          <p className="mt-3 text-4xl font-bold text-foreground">%{trackedProject.currentScore}</p>
        </div>
        <div className="rounded-3xl border border-border bg-background p-6">
          <p className="text-sm text-muted-foreground">{tGeo("strongest_area")}</p>
          <p className="mt-3 text-2xl font-bold text-foreground">{tData(`score_breakdown.${strongest.id}.title`)}</p>
          <p className="mt-1 text-sm text-primary">%{strongest.score}</p>
        </div>
        <div className="rounded-3xl border border-border bg-background p-6">
          <p className="text-sm text-muted-foreground">{tGeo("needs_attention")}</p>
          <p className="mt-3 text-2xl font-bold text-foreground">{tData(`score_breakdown.${weakest.id}.title`)}</p>
          <p className="mt-1 text-sm text-amber-600">%{weakest.score}</p>
        </div>
      </div>

      <div className="rounded-3xl border border-border bg-background p-6">
        <h2 className="text-xl font-semibold text-foreground">{tGeo("score_breakdown")}</h2>
        <p className="mt-2 text-sm text-muted-foreground">
          {tGeo("breakdown_subtitle")}
        </p>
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

      <div className="grid gap-6 lg:grid-cols-[1fr_1fr]">
        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tGeo("benchmark_overlay_title")}</h2>
          <p className="mt-2 text-sm text-muted-foreground">{tGeo("benchmark_overlay_subtitle")}</p>
          <div className="mt-6 space-y-4">
            {scoreBreakdown.map((item) => {
              const benchmarkValue = Math.min(item.score + (item.id === "structured_signals" ? 12 : 6), 100);

              return (
                <div key={`overlay-${item.id}`} className="rounded-2xl border border-border p-4">
                  <div className="flex items-center justify-between gap-3">
                    <p className="font-medium text-foreground">{tData(`score_breakdown.${item.id}.title`)}</p>
                    <div className="text-right text-sm">
                      <p className="font-medium text-foreground">%{item.score}</p>
                      <p className="text-muted-foreground">{tGeo("benchmark_value")}: %{benchmarkValue}</p>
                    </div>
                  </div>
                  <div className="mt-4 space-y-2">
                    <div className="h-2 rounded-full bg-muted">
                      <div className="h-2 rounded-full bg-primary" style={{ width: `${item.score}%` }} />
                    </div>
                    <div className="h-2 rounded-full bg-muted">
                      <div className="h-2 rounded-full bg-slate-400" style={{ width: `${benchmarkValue}%` }} />
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="rounded-3xl border border-border bg-background p-6">
          <h2 className="text-xl font-semibold text-foreground">{tGeo("time_delta_title")}</h2>
          <p className="mt-2 text-sm text-muted-foreground">{tGeo("time_delta_subtitle")}</p>
          <div className="mt-6 space-y-3">
            {timeComparisons.map((item) => (
              <div key={item.id} className="rounded-2xl border border-border px-4 py-3">
                <div className="flex items-center justify-between gap-3">
                  <p className="font-medium text-foreground">{tData(`time_comparison.${item.labelKey}`)}</p>
                  <span className="text-sm font-medium text-primary">%{item.score}</span>
                </div>
                <p className="mt-2 text-xs text-muted-foreground">
                  {tGeo("visibility_value")}: %{item.llmVisibility} · {tGeo("citations_value")}: {item.citations}
                </p>
              </div>
            ))}
          </div>
          {thwsBenchmark && bestBenchmark && (
            <div className="mt-6 rounded-2xl bg-muted p-4">
              <p className="text-sm font-medium text-foreground">{tGeo("summary_gap_title")}</p>
              <p className="mt-2 text-sm text-muted-foreground">
                {tGeo("summary_gap_body", {
                  current: thwsBenchmark.score,
                  leader: bestBenchmark.score,
                  leaderName: tData(`competitors.${bestBenchmark.id}.name`),
                })}
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
