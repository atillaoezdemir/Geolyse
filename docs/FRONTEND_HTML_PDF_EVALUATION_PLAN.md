# Frontend HTML + PDF Evaluation Implementation Plan

## 1. Purpose

This document is the implementation handoff for exposing the backend HTML/PDF evaluation pipeline
in the `frontend/geoAnalysis` Next.js application.

The backend can now return four content layers:

1. the independent HTML evaluation;
2. each linked PDF's independent evaluation;
3. the linked PDFs' group evaluation;
4. the combined HTML + linked-PDF page evaluation.

It can also return a fifth, project-level aggregate built from completed page aggregates.

The frontend implementation must make these layers understandable without mixing their scores,
statuses, findings, or recommendations. It must also replace the remaining mock project context in
the report flow with live backend data.

## 2. Scope

### In scope

- Add the new backend report fields to frontend TypeScript contracts.
- Show PDF status and aggregate score in the page list.
- Show HTML, individual PDF, PDF-group, combined page, and project evaluations separately.
- Show pipeline stages, waiting states, tokens, cost, and `report_ready` correctly.
- Replace hard-coded THWS project context in routes used by the report flow.
- Extract API/types/components from the current monolithic report page.
- Add Turkish, English, and German translations.
- Add responsive, accessible loading, empty, waiting, partial, failed, and completed states.
- Add frontend unit/component tests and a browser-level flow test.

### Explicitly out of scope

- Changing backend scoring or prompt behavior.
- Editing PDF content or uploading replacement PDFs.
- Rendering raw PDF pages inside the application.
- Generating a downloadable combined report PDF. There is currently no backend endpoint for this.
- Editing or rerunning a single PDF independently unless a dedicated backend endpoint is exposed to
  normal users.

## 3. Current Frontend State

The active frontend is:

```text
frontend/geoAnalysis
```

The application uses Next.js App Router, React 19, TypeScript, Tailwind CSS, `next-intl`, and the
existing authenticated `apiFetch` helper.

### Existing useful behavior

- Authentication and token refresh are centralized in `src/lib/auth.ts`.
- The report center already calls the real report list and detail endpoints.
- The site-fetch page already triggers a pipeline and polls its run status.
- Search, crawl-status filtering, and URL-selected page detail already exist.
- The design system already has cards, badges, theme support, and responsive Tailwind patterns.

### Existing gaps and risks

1. `src/app/[locale]/(authenticated)/recommendations/page.tsx` contains API types, fetching,
   state, formatting, list UI, and detail UI in one large client component.
2. Its `ReportPage`, `ReportList`, and `ReportDetail` types do not contain the new HTML/PDF fields.
3. The page currently displays only the legacy HTML-oriented summary, gaps, criteria, and raw LLM
   steps.
4. The page list has no PDF column and no combined page score column.
5. The project summary still reads legacy `project_score`/`aggregate_score`, which can be `null`.
   The new authoritative content result is `project_content_evaluation`.
6. `src/lib/mock-project.ts` still drives the project layout, sidebar, project overview, score,
   recommendations, and other prototype pages.
7. `src/components/ui/sidebar-component.tsx` constructs project URLs with the hard-coded
   `trackedProject.id` value `thws`, while real backend project IDs are UUIDs.
8. `src/app/[locale]/(authenticated)/projects/[id]/layout.tsx` displays the mock THWS name, domain,
   scan date, and score for every project ID.
9. `src/app/[locale]/(authenticated)/projects/[id]/recommendations/page.tsx` is a mock report-request
   screen and does not show the real page report.
10. `src/app/[locale]/(authenticated)/projects/new/page.tsx` simulates project creation with
    `setTimeout` and redirects to a fake project ID.
11. API errors in the report center are swallowed and converted into a generic no-data state.
12. Pipeline polling redirects immediately on `SUCCEEDED`, even when the run completed with
    `result_summary.report_ready=false`.
13. Pipeline stage details, waiting counts, retries, tokens, provider/model, and cost are not shown.
14. The list always requests `limit=50` but has no pagination controls.
15. Decimal costs can arrive as a JSON number or string depending on serialization; formatting is
    not centralized.
16. Recommendation fields are intentionally flexible backend objects, but the frontend has no
    safe normalizer for string/object variants.

## 4. Backend Endpoints to Use

### Project list and project detail

```http
GET /projects/
GET /projects/{project_id}
```

Use the real project ID, name, domain, website URL, scan time, and status. Do not derive project
identity from `mock-project.ts`.

### Page report list

```http
GET /reports/projects/{project_id}/pages
  ?search={optional}
  &status={optional}
  &limit={1..100}
  &offset={0..n}
```

This response includes:

- project metadata;
- crawl status counts;
- page rows;
- each row's `pdf_overview` when available;
- each row's `page_content_evaluation` when available;
- nullable `project_content_evaluation`.

### Page report detail

```http
GET /reports/projects/{project_id}/pages/{page_id}
```

This response additionally includes:

- `html_evaluation`;
- `linked_pdf_evaluations`;
- legacy HTML criterion details and LLM steps;
- content preview and crawl error.

### Trigger complete project analysis

Preferred generic endpoint:

```http
POST /pipelines/project-analysis/runs
Content-Type: application/json

{
  "project_id": "uuid",
  "run_ai": true,
  "process_pdfs": true,
  "llm_only": false,
  "ai_limit": 1,
  "url_ids": ["optional-page-uuid"]
}
```

The current admin compatibility endpoints can remain in use where appropriate:

```http
POST /admin/ai-pipeline/sites/fetch
POST /admin/ai-pipeline/projects/{project_id}/runs
```

### Pipeline status

```http
GET /pipeline-runs/{run_id}
GET /projects/{project_id}/pipeline-runs?limit=20
```

The UI must consume `status`, `current_stage`, `result_summary`, aggregate token/cost fields, and the
full `stages` array.

## 5. Frontend Type Contracts

Create shared contracts instead of keeping these types inside a page component.

Recommended file:

```text
src/lib/api/types.ts
```

At minimum define the following types. Names may be adjusted, but field semantics must stay the
same.

```ts
export type EvaluationStatus =
  | "pending"
  | "running"
  | "completed"
  | "partial"
  | "failed"
  | "waiting_for_inputs";

export type ScoreStatus =
  | "completed"
  | "partial"
  | "pending"
  | "failed"
  | "not_available";

export type MoneyValue = number | string | null;

export type RecommendationObject = {
  priority?: string;
  recommendation?: string;
  reason?: string;
  [key: string]: unknown;
};

export type RecommendationValue = string | RecommendationObject;

export type HtmlEvaluation = {
  evaluation_run_id: string;
  status: string;
  score: number | null;
  score_max: number | null;
  summary: string | null;
  gaps: string[];
  recommendations: string[];
};

export type PdfEvaluation = {
  evaluation_run_id: string | null;
  pdf_document_id: string;
  title: string | null;
  url: string;
  status: string;
  score: number | null;
  summary: string | null;
  strengths: string[];
  gaps: string[];
  recommendations: RecommendationValue[];
  extraction_quality_issues: string[];
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  estimated_cost: MoneyValue;
  cost_currency: string | null;
};

export type PdfOverview = {
  status: string;
  pdf_count: number;
  completed_count: number;
  overall_score: number | null;
  summary: string | null;
  strengths: string[];
  gaps: string[];
  recommendations: RecommendationValue[];
};

export type PageContentEvaluation = {
  evaluation_run_id: string;
  status: string;
  score: number | null;
  summary: string | null;
  html_strengths: string[];
  html_gaps: string[];
  pdf_contributions: string[];
  cross_content_issues: string[];
  recommendations: RecommendationValue[];
  provider: string;
  model: string;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  estimated_cost: MoneyValue;
  cost_currency: string | null;
};

export type ProjectContentEvaluation = {
  evaluation_run_id: string;
  status: string;
  score: number | null;
  summary: string | null;
  strongest_topics: string[];
  recurring_gaps: string[];
  prioritized_recommendations: RecommendationValue[];
  page_count: number;
  provider: string;
  model: string;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  estimated_cost: MoneyValue;
  cost_currency: string | null;
};
```

Extend the page contracts:

```ts
export type ReportPage = {
  // existing fields stay unchanged
  pdf_overview: PdfOverview | null;
  page_content_evaluation: PageContentEvaluation | null;
};

export type ReportList = {
  // existing fields stay unchanged
  project_content_evaluation: ProjectContentEvaluation | null;
};

export type ReportDetail = ReportPage & {
  // existing detail fields stay unchanged
  html_evaluation: HtmlEvaluation | null;
  linked_pdf_evaluations: PdfEvaluation[];
};
```

Define the full pipeline contracts from `services/api/src/pipelines/schemas.py`, including:

```ts
export type PipelineRunStatus =
  | "QUEUED"
  | "RUNNING"
  | "SUCCEEDED"
  | "FAILED"
  | "CANCELLED";

export type PipelineStageStatus =
  | "QUEUED"
  | "RUNNING"
  | "SUCCEEDED"
  | "FAILED"
  | "SKIPPED";

export type PipelineStage = {
  id: string;
  name: string;
  status: PipelineStageStatus;
  attempt: number;
  started_at: string | null;
  completed_at: string | null;
  metrics: Record<string, unknown>;
  error_count: number;
  failure_reason: string | null;
};

export type PipelineRun = {
  id: string;
  status: PipelineRunStatus;
  current_stage: string | null;
  result_summary: {
    report_ready?: boolean;
    aggregation?: Record<string, unknown>;
    comparison_to_previous_run?: Record<string, number>;
  };
  provider: string | null;
  model: string | null;
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
  estimated_cost: MoneyValue;
  cost_currency: string | null;
  error_count: number;
  error_message: string | null;
  stages: PipelineStage[];
  // Include all remaining counters from the backend schema.
};
```

Do not use `any` for report and pipeline responses.

## 6. Recommended Frontend File Structure

Refactor the report feature into a small feature module:

```text
src/
├── lib/
│   └── api/
│       ├── client.ts
│       ├── types.ts
│       ├── projects.ts
│       ├── reports.ts
│       └── pipelines.ts
├── hooks/
│   ├── use-project-report.ts
│   └── use-pipeline-run.ts
├── components/
│   └── reports/
│       ├── report-center.tsx
│       ├── project-content-summary.tsx
│       ├── page-report-table.tsx
│       ├── page-report-detail.tsx
│       ├── html-evaluation-card.tsx
│       ├── pdf-overview-card.tsx
│       ├── linked-pdf-list.tsx
│       ├── linked-pdf-card.tsx
│       ├── combined-page-evaluation-card.tsx
│       ├── recommendation-list.tsx
│       ├── evaluation-status-badge.tsx
│       ├── usage-metrics.tsx
│       └── pipeline-progress.tsx
└── app/[locale]/(authenticated)/
    ├── recommendations/page.tsx
    └── projects/[id]/recommendations/page.tsx
```

This is a recommendation, not a requirement to create one file per tiny component. The important
boundary is that network/types/state must no longer live in the same 700+ line page component as
all presentation logic.

## 7. API Client and Data State Plan

### 7.1 Centralize endpoint functions

Create typed wrappers around `apiFetch`:

- `getProjects()`
- `getProject(projectId)`
- `getProjectReportPages(params)`
- `getProjectReportPageDetail(projectId, pageId)`
- `getPipelineRun(runId)`
- `getProjectPipelineRuns(projectId, limit)`
- `triggerProjectAnalysis(payload)`

Each wrapper must:

- call `apiFetch`;
- parse successful JSON;
- parse backend `{detail: string}` errors;
- throw a typed application error instead of returning `null`/`[]` for every failure;
- accept an optional `AbortSignal` for page navigation and filter changes.

### 7.2 Separate UI states

Do not collapse these into one `isLoading` boolean:

- initial project list loading;
- report list loading;
- page detail loading;
- background report refresh;
- pipeline polling;
- recoverable API error;
- authentication error;
- empty project;
- empty filtered result.

### 7.3 Prevent stale detail responses

When users click pages quickly, an older detail response must not overwrite the newly selected page.
Use an `AbortController`, request ID, or equivalent stale-response guard.

### 7.4 Preserve URL state

Continue keeping these values in search parameters:

- `projectId`
- `page`
- `search`
- `status`
- `offset` or `pageNumber`

Changing project must reset selected page and pagination. Changing search/status must reset offset to
zero.

## 8. Report Center Information Architecture

### 8.1 Project-level header

Replace the legacy project average card with the new project aggregate when present.

Display:

- project content score;
- aggregate status;
- number of included pages;
- provider/model;
- token usage and estimated cost;
- summary;
- strongest topics;
- recurring gaps;
- prioritized recommendations.

Fallback rules:

- `project_content_evaluation === null`: show “Project content evaluation has not started.”
- `waiting_for_inputs`: show a waiting state, not a red fatal error.
- `failed`: show a failed state with a rerun link/action if the user has permission.
- `completed`: render the complete project summary.
- Do not silently fall back to a mock score.
- Keep legacy `project_score` and `aggregate_score` only as compatibility fields; label them clearly
  if temporarily displayed.

### 8.2 Page list/table

The desktop table should contain:

```text
Page | Crawl | HTML | PDFs | Combined | Updated | Open
```

Suggested mapping:

- Page: title/H1 and URL.
- Crawl: existing URL crawl status.
- HTML: `score_status` plus HTML availability. Do not invent an HTML aggregate score when
  `html_evaluation.score` is null.
- PDFs: `pdf_overview.overall_score`, `pdf_overview.pdf_count`, and overview status when available.
- Combined: `page_content_evaluation.score` and status.
- Updated: `last_crawled` formatted for the active locale.
- Open: detail action.

Important backend limitation:

`ReportPageRowDto` does not currently expose the raw linked-PDF count independently of
`pdf_overview`. While aggregation is waiting, the list may know only that the combined evaluation is
waiting, not exactly how many discovered PDFs are pending. The initial frontend may display
“Waiting” without a count. If a pending count is required in the list, request a backend addition
such as `linked_pdf_count` and `linked_pdf_status_counts` on `ReportPageRowDto`.

Responsive behavior:

- On tablet/mobile, replace the fixed CSS grid with stacked cards or horizontally scrollable table.
- Preserve title, URL, PDF state, and combined score without requiring horizontal scrolling for the
  primary information.
- Do not use color as the only status signal.

### 8.3 Page detail structure

Use either tabs or clearly separated sections in this order:

1. Combined page result
2. HTML result
3. PDF group result
4. Individual linked PDFs
5. Technical HTML criteria and LLM steps

Recommended tab names:

```text
Overview | HTML | PDFs | Technical details
```

The overview tab should contain the combined page evaluation and PDF group summary. The technical
tab should contain the existing criteria, prompts, raw responses, and parsed step outputs so normal
users are not overwhelmed by implementation details.

## 9. Combined HTML + PDF Page Evaluation UI

Create a prominent `CombinedPageEvaluationCard` based on `page_content_evaluation`.

Display:

- status badge;
- combined score;
- summary;
- HTML strengths;
- HTML gaps;
- information contributed by PDFs;
- cross-content issues;
- combined recommendations;
- provider/model;
- tokens and cost in a collapsible metadata area.

Visual grouping recommendation:

- strengths: neutral/green styling;
- gaps: amber styling;
- cross-content inconsistencies: rose styling;
- PDF contributions: blue/primary styling;
- recommendations: priority badge plus recommendation and reason.

Never merge `html_gaps`, `pdf_contributions`, and `cross_content_issues` into one unlabeled list.
Their meaning is different and the backend deliberately returns them separately.

Status behavior:

- `completed`: show all available sections.
- `waiting_for_inputs`: show a waiting banner and explain that HTML or a linked PDF is incomplete.
- `failed`: show the aggregate failure state without hiding completed independent HTML/PDF results.
- missing/null: show that combined evaluation has not been created yet.

## 10. Independent HTML Evaluation UI

Create an `HtmlEvaluationCard` from `html_evaluation`.

Display:

- status;
- summary;
- gaps;
- recommendations;
- score only when non-null;
- existing criterion breakdown below it.

Important score rule:

The current HTML evaluator intentionally keeps `final_score` nullable because its criteria are
independent measurements. The frontend must not convert null to `0`, an empty progress bar, or a
failed evaluation. Use the status and criterion scores instead.

The existing top-level `detail.summary`/`detail.gaps` fields are compatibility fields. New UI should
prefer the explicit `html_evaluation` object for the HTML section.

## 11. PDF Group Overview UI

Create a `PdfOverviewCard` from `pdf_overview`.

Display:

- number of PDFs;
- number completed;
- LLM-generated group score;
- group summary;
- group strengths;
- shared/combined gaps;
- group-level recommendations.

Do not calculate the group score in the browser. The backend explicitly produces a reasoned group
score; averaging individual PDF scores would violate the product contract.

If the page has no PDFs:

- `pdf_overview` is expected to be `null`;
- display a small “No linked PDFs” state;
- still show the completed HTML-only combined page evaluation when available.

## 12. Individual Linked PDF UI

Render `linked_pdf_evaluations` as cards or an accordion.

Each PDF header must show:

- title with file-name fallback;
- external URL action using `target="_blank"` and `rel="noreferrer"`;
- status badge;
- score when present;
- short summary.

Expanded content must show:

- strengths;
- gaps;
- recommendations;
- extraction-quality issues;
- input/output/total tokens;
- estimated cost and currency;
- evaluation ID only inside a technical metadata block, not as primary UI.

Status rules:

- no evaluation ID + `pending`: PDF discovered but evaluation not available;
- `running`: show progress/waiting state;
- `partial`: show completed findings and a visible partial warning;
- `failed`: show failure state without hiding the PDF link;
- `completed`: show full findings.

Extraction-quality issues must be visually distinct from content gaps. OCR/table/column extraction
warnings describe source reliability; they are not content recommendations.

## 13. Recommendation Rendering

Backend recommendation arrays may contain either strings or structured objects. Add one normalizer:

```ts
type NormalizedRecommendation = {
  priority: "high" | "medium" | "low" | "unknown";
  title: string;
  reason?: string;
};
```

Normalization rules:

- string: use the string as `title`, priority `unknown`;
- object with `recommendation`: use it as `title`;
- optional `priority`: normalize case and unknown values;
- optional `reason`: render as supporting text;
- unexpected object: safely stringify selected scalar fields or omit it; never render
  `[object Object]`.

Use the same `RecommendationList` for PDF, PDF group, combined page, and project results.

## 14. Pipeline Progress UI

Update `admin/site-fetch/page.tsx` to use the complete pipeline response.

Render the following ordered stages:

1. `discovery`
2. `html_crawl`
3. `pdf_processing`
4. `page_classification`
5. `llm_evaluation`
6. `pdf_llm_evaluation`
7. `page_content_aggregation`
8. `project_content_aggregation`
9. `comparison_report`

For each stage show:

- localized label;
- queued/running/succeeded/failed/skipped badge;
- start/end time or duration;
- error count;
- selected/completed/partial/failed/waiting/reused/retry counts when present;
- token/cost details for LLM stages;
- sanitized failure reason.

### Terminal run behavior

`SUCCEEDED` means the orchestration closed successfully; it does not always mean a content report is
ready.

Handle terminal states as follows:

- `SUCCEEDED` + `result_summary.report_ready === true`: show success and open the report.
- `SUCCEEDED` + `report_ready === false`: show “Pipeline completed; report is waiting for LLM
  inputs/quota” and link to the report without claiming completion.
- `FAILED`: show pipeline failure and failed stage.
- `CANCELLED`: show cancelled state.

Do not automatically redirect a `SUCCEEDED/report_ready=false` run as if the full report completed.
Either keep the user on the progress screen with an explicit “Open partial report” button or redirect
with a query flag that allows the report page to show a waiting banner.

### Polling rules

- Keep the existing two-second interval while `QUEUED`/`RUNNING`.
- Stop polling on every terminal status.
- Abort polling on unmount.
- On one transient polling error, show retrying state and retry with bounded backoff.
- Do not silently discard the active run after the first temporary network error.
- Avoid starting two concurrent polling loops.

## 15. Project Context and Mock Data Removal

This work is required for a real multi-project report experience.

### Sidebar

File:

```text
src/components/ui/sidebar-component.tsx
```

Required changes:

- Remove `trackedProject.id` from URL construction.
- Determine active project ID from route params when inside `/projects/[id]`.
- For global navigation, link to `/projects` rather than a fake THWS UUID.
- The reports link should preserve active project context when one exists.
- Keep prototype links separate until they use live data.

### Project layout

File:

```text
src/app/[locale]/(authenticated)/projects/[id]/layout.tsx
```

Required changes:

- Fetch `GET /projects/{id}`.
- Show live project name/domain/last scan.
- Show project aggregate score only when available.
- Add project-not-found and API-error states.
- Remove imports from `mock-project.ts`.

### Project recommendations route

File:

```text
src/app/[locale]/(authenticated)/projects/[id]/recommendations/page.tsx
```

Replace the mock report-request screen with one of these approaches:

1. render the shared `ReportCenter` component with project ID locked to the route ID; or
2. redirect to `/{locale}/recommendations?projectId={id}`.

The first option is recommended because it keeps users inside project navigation.

### Project list and overview

The following pages still use demo data and should be migrated after the report/PDF work:

- `src/app/[locale]/(authenticated)/projects/page.tsx`
- `src/app/[locale]/(authenticated)/projects/[id]/overview/page.tsx`
- `src/app/[locale]/(authenticated)/projects/[id]/geo-score/page.tsx`
- `src/app/[locale]/(authenticated)/dashboard/page.tsx`

Use real project/report/pipeline values where the backend supports them. Hide or label unsupported
benchmark/history/model-comparison widgets as demo; do not blend them with production data.

### New-project screen

Replace the simulated timeout in:

```text
src/app/[locale]/(authenticated)/projects/new/page.tsx
```

with `POST /projects/`, then optionally trigger `POST /pipelines/project-analysis/runs` and redirect
using the returned real UUID.

## 16. Admin Prompt Configuration

The admin prompt page receives all active steps from `/admin/ai-pipeline/config`. Confirm that the
new steps appear and can be edited:

- `pageContentAggregation`
- `projectContentAggregation`

Required UI checks:

- aggregation steps have no criterion; render them in a separate “Content aggregation” group;
- do not incorrectly attach them to a content-type criterion;
- preserve prompt editing and active/inactive controls;
- show input keys (`html_evaluation`, `pdf_evaluations`, `project_metadata`, `page_evaluations`);
- add translations for step names/descriptions if the page localizes known codes.

## 17. Internationalization

Add equivalent keys to all three files:

```text
src/messages/tr.json
src/messages/en.json
src/messages/de.json
```

Minimum translation groups:

- project aggregate labels;
- HTML evaluation labels;
- PDF overview labels;
- linked PDF labels;
- combined page labels;
- strengths/gaps/contributions/cross-content issues;
- extraction quality warnings;
- tokens/cost/provider/model;
- all evaluation statuses;
- all pipeline stage names;
- report-ready/partial/waiting messages;
- retry/polling error actions;
- pagination controls;
- “Open source PDF” action.

Do not hard-code Turkish status text in component logic. Use `next-intl` and locale-aware number/date
formatting.

## 18. Formatting Helpers

Create and test shared helpers:

- `formatScore(number | null)`
- `formatMoney(MoneyValue, currency, locale)`
- `formatTokens(number, locale)`
- `formatDateTime(string | null, locale)`
- `formatDuration(startedAt, completedAt)`
- `normalizeRecommendation(value)`
- `evaluationStatusLabel(status, translator)`
- `pipelineStageLabel(stageName, translator)`

Rules:

- null score is `—`, never `0`;
- score is clamped visually to 0–100 but invalid backend values should be logged/flagged;
- null cost is “Not available”, not `$0`;
- true zero cost can be displayed as zero;
- token values use locale separators;
- URLs use safe external-link attributes.

## 19. Loading, Empty, Waiting, and Error States

Every major block must have its own state.

### Loading

- Use skeleton cards matching final layout.
- Keep existing report visible during background refresh to prevent layout jumps.

### Empty

Differentiate:

- no projects;
- project has no crawled pages;
- filter has no matches;
- page has no PDFs;
- page has PDFs but evaluations have not started;
- project aggregate has not started.

### Waiting

`waiting_for_inputs` is not a fatal error. Explain that one or more HTML/PDF evaluations are
missing, partial, or failed and a later run can resume.

### Partial

Show available content and a warning. Do not hide completed chunk/document findings.

### Failed

Show a concise error state and retry/re-run action where authorized. Do not expose raw secrets or
provider payloads.

### API/network errors

Display a retry button and distinguish API unavailable, unauthorized, forbidden, not found, and
validation errors when possible.

## 20. Accessibility and Interaction Requirements

- Every tab must support keyboard navigation and correct ARIA roles.
- Accordions must use buttons with `aria-expanded` and associated content IDs.
- Status must have text/icon in addition to color.
- Ensure light/dark contrast for green, amber, blue, and rose callouts.
- External PDF links must have an accessible label.
- Loading status updates should use a non-disruptive `aria-live="polite"` region.
- Tables need semantic headers or an accessible card alternative on mobile.
- Long URLs, summaries, and recommendations must wrap without breaking layout.
- Raw prompt/response details must not force the main detail page to extreme width.
- Preserve visible focus styles.

## 21. Performance Requirements

- Do not fetch detail for every page row; fetch only the selected page.
- Keep list and detail requests independently cacheable in component state.
- Abort obsolete filter/detail requests.
- Add pagination using backend `limit`/`offset`; do not download all pages.
- Lazy-render expanded PDF card bodies when a page has many PDFs.
- Avoid rendering raw prompt/response blocks until the technical tab is opened.
- Do not poll report endpoints while a pipeline status endpoint already indicates terminal state.

## 22. Testing Plan

### Type and helper tests

- Parse completed and waiting report responses.
- Normalize string and structured recommendations.
- Format null/zero/string/number cost safely.
- Map all known statuses and stage names.

### Component tests

- Page with no PDF shows HTML-only combined result and “No linked PDFs.”
- Page with B and C PDFs shows two independent cards.
- PDF overview score comes from backend and is not averaged in frontend.
- PDF contribution appears separately from HTML gaps.
- Extraction-quality warnings appear separately from content gaps.
- Waiting page aggregate does not show a fake zero score.
- Failed combined aggregate does not hide completed individual PDF results.
- Project aggregate renders strongest topics, recurring gaps, and recommendations.
- Structured recommendation object renders priority, title, and reason.
- Null HTML score does not display as failed/zero.

### Report-center integration tests

- Project selection updates URL and reloads report.
- Search/status changes preserve project and reset pagination.
- Selected page remains encoded in URL.
- Stale detail response cannot replace a newer selection.
- API error shows retry rather than generic empty data.

### Pipeline tests

- All nine stages render in order.
- Waiting/reused/retry/token/cost metrics render when present.
- `SUCCEEDED + report_ready=true` displays ready state.
- `SUCCEEDED + report_ready=false` displays completed-but-waiting state.
- Failed and cancelled runs stop polling.
- Polling cleanup prevents updates after unmount.

### Responsive and accessibility tests

- Desktop, tablet, and mobile report layouts.
- Keyboard-only navigation for tabs/accordions.
- Screen-reader labels for status, score, and external links.
- Light and dark theme snapshots or manual contrast review.

### Commands

Run from `frontend/geoAnalysis`:

```bash
npm install
npm run lint
npm run build
```

If a frontend test runner is added, include its command in `package.json` and CI documentation.

## 23. Suggested Implementation Order

### Phase 1 — Contracts and API layer

1. Create shared report/project/pipeline types.
2. Create typed API wrappers and typed errors.
3. Add formatters and recommendation normalization.
4. Keep existing UI working with the extracted data layer.

### Phase 2 — Report center PDF integration

1. Extend report list rows with PDF and combined statuses.
2. Add project-content summary.
3. Add combined page result.
4. Add explicit HTML result.
5. Add PDF group overview.
6. Add individual PDF cards.
7. Move technical HTML steps behind a tab/details section.
8. Add pagination and improved loading/error states.

### Phase 3 — Pipeline progress

1. Expand pipeline response type.
2. Render stage timeline and metrics.
3. Handle `report_ready` separately from run success.
4. Improve polling recovery and terminal behavior.

### Phase 4 — Real project context

1. Remove hard-coded project ID from sidebar.
2. Load real project in project layout.
3. Reuse report center inside project recommendations route.
4. Replace simulated project creation.
5. Gradually replace or label remaining dashboard mocks.

### Phase 5 — i18n, accessibility, tests, cleanup

1. Complete TR/EN/DE keys.
2. Run keyboard and responsive review.
3. Add component/integration tests.
4. Run lint and production build.
5. Remove report-related dead mock data only after no imports remain.

## 24. Acceptance Criteria

The frontend work is complete when all conditions below are true:

- A selected HTML page displays its independent HTML result.
- Every linked PDF is visible with its own status and result.
- The PDF group assessment is shown separately.
- The combined HTML + PDF assessment is shown separately.
- PDF-only contributions and HTML gaps cannot be confused visually.
- The project aggregate is visible at report level.
- No PDF group score is calculated in the browser.
- Waiting, partial, failed, and completed states are all distinguishable.
- A successful pipeline with `report_ready=false` is not presented as a ready report.
- Tokens and cost are shown without double counting reused results.
- Project routes use backend UUIDs and live project metadata.
- The report flow no longer depends on `trackedProject`.
- The global and project-scoped report routes share implementation rather than duplicating it.
- Search, filters, selected page, and pagination survive navigation through URL parameters.
- Turkish, English, and German UI strings are complete.
- Mobile and keyboard usage are functional.
- `npm run lint` and `npm run build` pass.

## 25. Backend Follow-ups the Frontend Developer May Need

These are not blockers for the first frontend implementation, but should be raised rather than
worked around with invented data:

1. Add `linked_pdf_count` and optionally linked-PDF status counts to `ReportPageRowDto` if pending
   PDF counts must be visible before aggregation completes.
2. Add a downloadable report-generation endpoint if the product truly requires a final exported
   PDF file. The current backend returns JSON report data; it does not create a downloadable PDF.
3. Add a user-facing single-PDF rerun endpoint if the UI needs a retry button on an individual PDF.
4. Add structured waiting reasons to the report DTO if product UX needs to name exactly which input
   blocked aggregation. The current page aggregate status is available, but waiting reasons are not
   exposed as a dedicated typed field.
5. Consider a dedicated project summary endpoint if project layout/dashboard should avoid fetching
   the complete first page of report rows merely to obtain `project_content_evaluation`.

## 26. Definition of Done for Handoff

Before opening the frontend merge request, the implementer should include:

- screenshots for desktop and mobile;
- one completed HTML + PDF example;
- one HTML-only example;
- one `waiting_for_inputs` example;
- one failed/partial example;
- pipeline timeline screenshot;
- test/lint/build output;
- a short list of any backend follow-ups used by the UI;
- confirmation that no real API key, raw secret, or customer-sensitive prompt payload was added to
  frontend code, screenshots, fixtures, or logs.
