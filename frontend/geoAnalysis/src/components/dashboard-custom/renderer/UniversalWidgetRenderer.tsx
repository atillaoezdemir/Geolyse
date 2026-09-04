"use client";

import React from "react";
import { DashboardContextMap, DashboardScope } from "../types";

// Workspace Widgets
import { WorkspaceKpiWidget } from "./widgets/workspace/WorkspaceKpiWidget";
import { WorkloadProgressWidget } from "./widgets/workspace/WorkloadProgressWidget";
import { QuickAccessProjectsWidget } from "./widgets/workspace/QuickAccessProjectsWidget";
import { BenchmarkSummaryWidget } from "./widgets/workspace/BenchmarkSummaryWidget";
import { WorkspaceTotalSpendTrackerWidget } from "./widgets/workspace/WorkspaceTotalSpendTrackerWidget";
import { WorkspaceProjectsRankingWidget } from "./widgets/workspace/WorkspaceProjectsRankingWidget";
import { WorkspacePipelineMonitorWidget } from "./widgets/workspace/WorkspacePipelineMonitorWidget";
import { WorkspaceCrawlHealthMatrixWidget } from "./widgets/workspace/WorkspaceCrawlHealthMatrixWidget";

// Project Widgets
import { ProjectKpiCardsWidget } from "./widgets/project/ProjectKpiCardsWidget";
import { HoneycombClusterWidget } from "./widgets/project/HoneycombClusterWidget";
import { ScoreEvolutionChartWidget } from "./widgets/project/ScoreEvolutionChartWidget";
import { CriteriaRadarWidget } from "./widgets/project/CriteriaRadarWidget";
import { ScoreBandsDonutWidget } from "./widgets/project/ScoreBandsDonutWidget";
import { TopPagesWidget } from "./widgets/project/TopPagesWidget";
import { CriticalPagesAlertWidget } from "./widgets/project/CriticalPagesAlertWidget";
import { CrawlIndexingHealthWidget } from "./widgets/project/CrawlIndexingHealthWidget";
import { DimensionWeaknessRadarWidget } from "./widgets/project/DimensionWeaknessRadarWidget";
import { ActionableKanbanSummaryWidget } from "./widgets/project/ActionableKanbanSummaryWidget";
import { PdfDocumentIntelligenceWidget } from "./widgets/project/PdfDocumentIntelligenceWidget";
import { ProjectCostSpendTrackerWidget } from "./widgets/project/ProjectCostSpendTrackerWidget";

// Benchmark Widgets
import { BenchmarkLeaderboardWidget } from "./widgets/benchmark/BenchmarkLeaderboardWidget";
import { CurriculumMatrixWidget } from "./widgets/benchmark/CurriculumMatrixWidget";
import { HeadToHeadRadarWidget } from "./widgets/benchmark/HeadToHeadRadarWidget";
import { GapOpportunityMatrixWidget } from "./widgets/benchmark/GapOpportunityMatrixWidget";
import { PageDuelsBattleWidgetV2 } from "./widgets/benchmark/PageDuelsBattleWidgetV2";
import { MetricPercentileGaugeWidget } from "./widgets/benchmark/MetricPercentileGaugeWidget";
import { BenchmarkClusterCostTrackerWidget } from "./widgets/benchmark/BenchmarkClusterCostTrackerWidget";

// Changes / Differential Widgets
import { DeltaKpiCardsWidget } from "./widgets/changes/DeltaKpiCardsWidget";
import { CriteriaDiffChartWidget } from "./widgets/changes/CriteriaDiffChartWidget";
import { CriteriaRadarFootprintWidget } from "./widgets/changes/CriteriaRadarFootprintWidget";
import { EvolutionTimelineWidget } from "./widgets/changes/EvolutionTimelineWidget";
import { TierMigrationWidget } from "./widgets/changes/TierMigrationWidget";
import { CategoryProgressionWidget } from "./widgets/changes/CategoryProgressionWidget";
import { PageMoversWidget } from "./widgets/changes/PageMoversWidget";
import { RegressionDetectorWidget } from "./widgets/changes/RegressionDetectorWidget";
import { DimensionDriftWaterfallWidget } from "./widgets/changes/DimensionDriftWaterfallWidget";
import { RecommendationResolutionRateWidget } from "./widgets/changes/RecommendationResolutionRateWidget";
import { PageChurnTrackerWidget } from "./widgets/changes/PageChurnTrackerWidget";
import { ChangeRunCostDeltaWidget } from "./widgets/changes/ChangeRunCostDeltaWidget";

interface UniversalWidgetRendererProps<S extends DashboardScope> {
  scope: S;
  widgetId: string;
  contextData: DashboardContextMap[S];
}

export function UniversalWidgetRenderer<S extends DashboardScope>({
  scope,
  widgetId,
  contextData,
}: UniversalWidgetRendererProps<S>) {
  switch (widgetId) {
    // ================= WORKSPACE =================
    case "ws_kpi_metrics":
      return <WorkspaceKpiWidget context={contextData as DashboardContextMap["workspace"]} />;
    case "ws_workload_progress":
      return <WorkloadProgressWidget context={contextData as DashboardContextMap["workspace"]} />;
    case "ws_quick_access":
      return <QuickAccessProjectsWidget context={contextData as DashboardContextMap["workspace"]} />;
    case "ws_benchmark_summary":
      return <BenchmarkSummaryWidget context={contextData as DashboardContextMap["workspace"]} />;
    case "ws_total_spend_tracker":
      return <WorkspaceTotalSpendTrackerWidget context={contextData as DashboardContextMap["workspace"]} />;
    case "ws_projects_ranking":
      return <WorkspaceProjectsRankingWidget context={contextData as DashboardContextMap["workspace"]} />;
    case "ws_pipeline_monitor":
      return <WorkspacePipelineMonitorWidget context={contextData as DashboardContextMap["workspace"]} />;
    case "ws_crawl_health_matrix":
      return <WorkspaceCrawlHealthMatrixWidget context={contextData as DashboardContextMap["workspace"]} />;

    // ================= PROJECT =================
    case "prj_kpi_cards":
      return <ProjectKpiCardsWidget context={contextData as DashboardContextMap["project"]} />;
    case "prj_honeycomb_cluster":
      return <HoneycombClusterWidget context={contextData as DashboardContextMap["project"]} />;
    case "prj_score_evolution":
      return <ScoreEvolutionChartWidget context={contextData as DashboardContextMap["project"]} />;
    case "prj_llm_criteria_radar":
      return <CriteriaRadarWidget context={contextData as DashboardContextMap["project"]} />;
    case "prj_score_bands_donut":
      return <ScoreBandsDonutWidget context={contextData as DashboardContextMap["project"]} />;
    case "prj_top_pages":
      return <TopPagesWidget context={contextData as DashboardContextMap["project"]} />;
    case "prj_critical_pages_alert":
      return <CriticalPagesAlertWidget context={contextData as DashboardContextMap["project"]} />;
    case "prj_crawl_indexing_health":
      return <CrawlIndexingHealthWidget context={contextData as DashboardContextMap["project"]} />;
    case "prj_dimension_weakness_radar":
      return <DimensionWeaknessRadarWidget context={contextData as DashboardContextMap["project"]} />;
    case "prj_actionable_kanban_summary":
      return <ActionableKanbanSummaryWidget context={contextData as DashboardContextMap["project"]} />;
    case "prj_pdf_document_intelligence":
      return <PdfDocumentIntelligenceWidget context={contextData as DashboardContextMap["project"]} />;
    case "prj_cost_spend_tracker":
      return <ProjectCostSpendTrackerWidget context={contextData as DashboardContextMap["project"]} />;

    // ================= BENCHMARK =================
    case "bm_leaderboard":
      return <BenchmarkLeaderboardWidget context={contextData as DashboardContextMap["benchmark"]} />;
    case "bm_curriculum_matrix":
      return <CurriculumMatrixWidget context={contextData as DashboardContextMap["benchmark"]} />;
    case "bm_head_to_head_radar":
      return <HeadToHeadRadarWidget context={contextData as DashboardContextMap["benchmark"]} />;
    case "bm_gap_opportunity_matrix":
      return <GapOpportunityMatrixWidget context={contextData as DashboardContextMap["benchmark"]} />;
    case "bm_page_duels_battle":
      return <PageDuelsBattleWidgetV2 context={contextData as DashboardContextMap["benchmark"]} />;
    case "bm_metric_percentile_gauge":
      return <MetricPercentileGaugeWidget context={contextData as DashboardContextMap["benchmark"]} />;
    case "bm_cluster_cost_tracker":
      return <BenchmarkClusterCostTrackerWidget context={contextData as DashboardContextMap["benchmark"]} />;

    // ================= PROJECT CHANGES / DIFFERENTIAL =================
    case "chg_delta_kpis":
      return <DeltaKpiCardsWidget context={contextData as DashboardContextMap["project_changes"]} />;
    case "chg_criteria_diff_chart":
      return <CriteriaDiffChartWidget context={contextData as DashboardContextMap["project_changes"]} />;
    case "chg_criteria_radar_footprint":
      return <CriteriaRadarFootprintWidget context={contextData as DashboardContextMap["project_changes"]} />;
    case "chg_evolution_timeline":
      return <EvolutionTimelineWidget context={contextData as DashboardContextMap["project_changes"]} />;
    case "chg_tier_migration":
      return <TierMigrationWidget context={contextData as DashboardContextMap["project_changes"]} />;
    case "chg_category_progression":
      return <CategoryProgressionWidget context={contextData as DashboardContextMap["project_changes"]} />;
    case "chg_pages_movers":
      return <PageMoversWidget context={contextData as DashboardContextMap["project_changes"]} />;
    case "chg_regression_detector":
      return <RegressionDetectorWidget context={contextData as DashboardContextMap["project_changes"]} />;
    case "chg_dimension_drift_waterfall":
      return <DimensionDriftWaterfallWidget context={contextData as DashboardContextMap["project_changes"]} />;
    case "chg_recommendation_resolution_rate":
      return <RecommendationResolutionRateWidget context={contextData as DashboardContextMap["project_changes"]} />;
    case "chg_page_churn_tracker":
      return <PageChurnTrackerWidget context={contextData as DashboardContextMap["project_changes"]} />;
    case "chg_run_cost_delta":
      return <ChangeRunCostDeltaWidget context={contextData as DashboardContextMap["project_changes"]} />;

    default:
      return (
        <div className="flex h-40 flex-col items-center justify-center rounded-2xl border border-dashed p-4 text-center">
          <p className="text-xs font-semibold text-foreground">Widget not found: {widgetId}</p>
          <p className="text-[10px] text-muted-foreground mt-0.5">Scope: {scope}</p>
        </div>
      );
  }
}
