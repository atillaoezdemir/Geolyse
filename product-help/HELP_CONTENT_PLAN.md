# GEOlyse Product Help Content Plan (Master Reference)

This document is the canonical index and specification for the GEOlyse Product Knowledge Base (Help Booklet). It covers all 182 functional topics across 13 domains in English (`content/en/`) and German (`content/de/`).

---

## 1. Architecture & Core Objectives

GEOlyse Copilot and the Help Booklet serve as an authoritative, conversational guide to all platform features, workflows, screen navigation, and diagnostic procedures.

### Retrieval Hierarchy
1. **Exact Suggested Prompt**: When a user clicks a suggested prompt chip or types the exact prompt, Copilot immediately routes to the providing article.
2. **Exact Intent / Alias Matching**: Multi-word intent matching (+8 points) and distinct keyword matching (+3 points), with context weighting (+2 points).
3. **LLM Context Injection**: Verified catalog snippets are injected into the Gemini context window when API is active.
4. **Fallback Safety**: If no verified article matches, Copilot safely returns: *"I don't have verified help content for this topic"* rather than hallucinating features.

---

## 2. Mandatory Article Structure & Rules

Every Markdown file (`{category}/{id}.md`) strictly complies with:

### YAML Frontmatter Contract
```yaml
---
id: create-project
version: 1
title: Creating a Project
locale: en # or de
visibility: authenticated
contexts:
  - global
  - projects
intents:
  - create project
  - add new website
  - start a website audit
keywords:
  - new project
  - website
  - domain
  - root url
suggested_prompts:
  - How do I create a new project?
  - Which URL should I enter for a project?
actions:
  - open_create_project
related_articles:
  - project-settings
  - url-validation
last_reviewed: 2026-09-05
---
```

### Strict Markdown Headings
Every article must strictly contain only these 4 second-level headings:
- `## Short answer`
- `## Steps`
- `## What happens next?`
- `## Important notes`

### Length & Style Limits
- **Word count**: Strictly between **150 and 350 words** per article.
- **Tone**: Professional, action-oriented, precise.
- **Route URLs**: No raw internal routes (e.g. `/{locale}/projects/new`) in prose; UI areas and action buttons are referenced by label and action ID.

---

## 3. Product Realities & Boundaries

1. **Dashboard Customization**:
   - Supported via `CustomizableDashboard` on Global Dashboard, Project Overview, and Benchmark views.
   - Users can toggle Edit Mode, add widgets from the catalog, remove widgets, resize 2D cards, and drag-and-drop cards.
   - Layout configurations are saved per scope in browser `localStorage`.
2. **Benchmark Clusters**:
   - Grouping projects for side-by-side comparative audits, peer rankings, and curriculum matrices.
   - Presets (e.g. German Universities of Excellence) and custom clusters supported.
   - Members can define custom crawl scopes and URL limits inside the benchmark without changing the parent project.
   - **Crucial Invariant**: Deleting a benchmark cluster deletes only the cluster and memberships; it **never** deletes underlying project records.
3. **The 6 Canonical Criteria**:
   - Coverage, Evidence, Coherence, Clarity, Authority, Citation.
4. **Single-Admin Model**:
   - Authentication is powered by `AdminUser` and `AuthSession`. No multi-tenant team workspaces or user-role delegations exist.
5. **Copilot Action Boundaries**:
   - **Permitted Pending Actions**: `start_analysis`, `rerun_analysis`, `cancel_analysis`, `set_project_status`, `update_task_status`, `generate_formal_report`.
   - **Forbidden Actions**: Deleting projects, changing passwords, modifying env vars, editing crawler limits/robots directly, accessing external projects.

---

## 4. Master Topic Directory (182 Topics)

### 1. General (`general/` - 10 topics)
- `welcome.md`: Platform introduction & mission
- `product-overview.md`: Architectural pillars & workflow overview
- `platform-navigation.md`: Navigating sidebar, header & scopes
- `dashboard-overview.md`: Global metrics & system status
- `dashboard-customization.md`: Customizing dashboard widgets, edit mode & layout engine
- `glossary.md`: Key terminology & 6 canonical criteria definitions
- `geo-and-generative-engine-optimization.md`: What GEO is & search engine mechanics
- `data-and-analysis-lifecycle.md`: End-to-end data lifecycle from crawl to report
- `privacy-and-data-retention.md`: Data storage, audit retention & privacy rules
- `supported-languages.md`: Bilingual platform support & content analysis

### 2. Account & Authentication (`account/` - 7 topics)
- `signing-in.md`: Logging into the administrative portal
- `session-expired.md`: Handling token expiration & auto-reconnect
- `account-profile.md`: Managing administrator name & contact email
- `change-password.md`: Password update flow & validation
- `account-security.md`: Authentication security & session isolation
- `logout-and-session-revocation.md`: Signing out & clearing tokens
- `admin-access.md`: Single-admin system model & protected admin areas

### 3. Projects (`projects/` - 13 topics)
- `projects-overview.md`: Catalog of active, inactive & archived projects
- `create-project.md`: Initiating a new website project
- `project-required-details.md`: Mandatory fields (name, root URL) vs optional settings
- `url-validation.md`: Domain & root URL verification rules
- `project-list-and-search.md`: Filtering & searching projects
- `missing-project.md`: Locating missing projects via status filters
- `project-overview.md`: Project overview metrics & customizable cards
- `project-settings.md`: Configuring crawl parameters & limits
- `project-identity.md`: Editing project name, domain & base URLs
- `project-status.md`: Active, Inactive, and Archived states
- `archive-project.md`: Archiving & restoring projects
- `delete-project.md`: Permanent project removal & data cascade
- `project-status-vs-analysis-status.md`: Project lifecycle vs pipeline execution status

### 4. URL Scope & Management (`urls/` - 14 topics)
- `url-scope-overview.md`: Understanding discovered, included & excluded URLs
- `add-url-to-project-scope.md`: Adding manual target URLs to analysis scope
- `remove-url-from-project-scope.md`: Excluding unwanted URLs from crawls
- `restore-excluded-url.md`: Re-enabling excluded URLs for future runs
- `include-path-prefixes.md`: Targeting specific sections (e.g. `/study-programs`)
- `exclude-path-prefixes.md`: Bypassing irrelevant sections (e.g. `/news`, `/login`)
- `allowed-hosts-and-subdomains.md`: Multi-domain and subdomain crawl scope
- `crawl-limits.md`: Maximum URL boundaries per run
- `crawl-depth.md`: Crawl depth levels and hierarchy traversal
- `robots-txt.md`: Respecting robots.txt rules & crawler user-agent
- `sitemaps.md`: XML sitemap discovery & processing
- `url-discovery.md`: Automated internal link extraction
- `unsupported-url.md`: Non-standard schemes (mailto, tel, FTP)
- `blocked-or-private-url.md`: Password-protected, intranet & firewall-restricted URLs

### 5. Analysis & Pipeline Runs (`analysis/` - 20 topics)
- `analysis-overview.md`: Prefect pipeline execution architecture
- `start-analysis.md`: Starting an audit run
- `analysis-stages.md`: The 5 sequential pipeline execution stages
- `discovery-stage.md`: Stage 1: URL discovery & sitemap parsing
- `content-extraction-stage.md`: Stage 2: HTML downloading & content cleaning
- `pdf-processing-stage.md`: Stage 3: PDF downloading, text parsing & OCR
- `llm-evaluation-stage.md`: Stage 4: AI multi-criteria evaluation
- `synthesis-stage.md`: Stage 5: Score aggregation & recommendation synthesis
- `analysis-history.md`: Audit history timeline & run records
- `run-detail.md`: Inspecting logs & stage metrics for a run
- `pipeline-status.md`: Understanding execution state indicators
- `queued-running-completed-failed.md`: State definitions & transitions
- `cancel-analysis.md`: Safely cancelling an active pipeline run
- `retry-failed-analysis.md`: Retrying failed runs
- `rerun-analysis.md`: Triggering a full re-analysis after website changes
- `no-results-yet.md`: Empty states for newly created projects
- `analysis-failed.md`: Diagnosing pipeline run failures
- `analysis-duration.md`: Run time factors (PDFs, OCR, LLM rate limits)
- `active-run-conflict.md`: Preventing concurrent runs on the same project
- `pipeline-run-id.md`: Locating & copying UUID run identifiers

### 6. Research, Pages & PDFs (`research/` - 16 topics)
- `research-overview.md`: Research area & audit inspector
- `page-findings-overview.md`: Page findings table & evaluation summaries
- `page-detail.md`: In-depth page analysis view
- `page-audit-signals.md`: Machine-readability signals per page
- `page-evidence.md`: Factual excerpts and AI evidence quotes
- `page-score.md`: Page-level GEO score derivation
- `linked-pdfs.md`: Tracking linked PDF documents
- `pdf-library.md`: PDF catalog & processing overview
- `pdf-detail.md`: Detailed PDF audit metrics
- `pdf-processing-status.md`: PDF lifecycle states (Pending, OCR, Evaluated)
- `pdf-ocr.md`: OCR extraction on scanned PDF documents
- `pdf-evaluation.md`: Evaluating academic PDFs against criteria
- `pdf-content-snapshots.md`: Viewing parsed PDF text snippets
- `keywords.md`: Keyword density & relevance analysis
- `ai-engines.md`: Simulated engine visibility (ChatGPT, Perplexity, Gemini)
- `geo-insights.md`: Thematic opportunities & content gaps

### 7. GEO Scores (`scores/` - 14 topics)
- `geo-score-overview.md`: 0-100 overall score scale & performance bands
- `understand-geo-score.md`: Score calculation across 6 criteria
- `score-criteria.md`: Overview of the 6 canonical evaluation criteria
- `coverage.md`: Criterion 1: Direct Information Coverage
- `evidence.md`: Criterion 2: Factual Grounding & Verifiable Data
- `coherence.md`: Criterion 3: Logical Structure & Consistency
- `clarity.md`: Criterion 4: Readability & Formatting
- `authority.md`: Criterion 5: Institutional Expertise & Citations
- `citation.md`: Criterion 6: Citation Signals & Structured Attribution
- `low-score.md`: Diagnosing low score causes & remediation
- `score-change.md`: Why scores increase or decrease over time
- `score-history.md`: Tracking historical score evolution
- `score-update-timing.md`: When scores update (synthesis completion)
- `page-and-pdf-score-impact.md`: Page & PDF weighting in aggregate score

### 8. Recommendations & Tasks (`recommendations/` - 14 topics)
- `recommendations-overview.md`: Recommendations dashboard & guidance
- `recommendation-priority.md`: High, Medium, Low priority definitions
- `recommendation-status.md`: Workflow states: Open, Done, Dismissed
- `mark-task-done.md`: Marking completed optimizations
- `dismiss-task.md`: Dismissing non-applicable recommendations
- `reopen-task.md`: Re-opening dismissed or completed tasks
- `recommendation-evidence.md`: Examining page citations backing a task
- `page-recommendations.md`: Page-specific actionable fixes
- `pdf-recommendations.md`: PDF document-specific improvements
- `content-gaps.md`: Addressing missing thematic content
- `citation-signals.md`: Enhancing reference structures for AI search
- `global-tasks.md`: Global cross-project task management
- `sorting-and-filtering.md`: Filtering tasks by priority and status
- `reanalyze-after-fix.md`: Verifying fixes with a follow-up analysis run

### 9. Reports (`reports/` - 14 topics)
- `reports-overview.md`: Reports hub & executive deliverables
- `formal-report-overview.md`: Publication-ready formal audit reports
- `formal-report-prerequisites.md`: Prerequisites for report generation
- `generate-formal-report.md`: Triggering formal report creation
- `formal-report-language.md`: Generating reports in English or German
- `formal-report-status.md`: Report statuses: Generating, Completed, Failed
- `formal-report-failed.md`: Resolving report generation errors
- `formal-report-history.md`: Permanent archive of generated reports
- `formal-report-preview.md`: In-browser report preview
- `download-formal-report.md`: Downloading reports as PDF
- `export-report-data.md`: Exporting raw metrics (CSV/JSON)
- `share-results.md`: Sharing findings with stakeholders
- `dashboard-analytics.md`: Advanced chart views & score distributions
- `project-score-history.md`: Long-term historical progress curves

### 10. Benchmark Clusters (`benchmarks/` - 19 topics)
- `benchmarks-overview.md`: Benchmark clusters hub & comparative analysis
- `benchmark-cluster.md`: What a benchmark cluster is & use cases
- `create-benchmark-cluster.md`: Creating a new benchmark cluster
- `benchmark-presets.md`: Using built-in comparison presets
- `custom-benchmark.md`: Creating custom peer comparison groups
- `add-project-to-benchmark.md`: Adding member projects to clusters
- `remove-project-from-benchmark.md`: Removing a project from a cluster
- `benchmark-member-settings.md`: Cluster-specific member overrides
- `benchmark-member-crawl-scope.md`: Scoping member crawl paths within benchmarks
- `benchmark-member-limits.md`: Setting member-specific URL limits for benchmarks
- `trigger-benchmark-analysis.md`: Running cluster-wide comparative audits
- `benchmark-analytics.md`: Comparative analytics & customizable widgets
- `benchmark-rankings.md`: Peer rankings & competitive leaderboards
- `benchmark-score-comparison.md`: Criteria-by-criteria member comparisons
- `benchmark-page-matches.md`: Comparative study program page matches
- `curriculum-matrix.md`: Higher-education curriculum comparison matrix
- `benchmark-settings.md`: Updating cluster details and members
- `delete-benchmark-cluster.md`: Deleting a cluster (does NOT delete member projects)
- `benchmark-vs-project.md`: Single project audits vs benchmark clusters

### 11. Admin AI Pipeline & Site Fetch (`admin/` - 11 topics)
- `ai-pipeline-overview.md`: AI Pipeline admin center
- `ai-pipeline-prompts.md`: Managing LLM prompt definitions
- `ai-pipeline-steps.md`: Configuring active evaluation stages
- `content-types-and-criteria.md`: Mapping criteria to content types
- `enable-or-disable-pipeline-step.md`: Toggling pipeline evaluation steps
- `site-fetch-overview.md`: Site Fetch diagnostic sandbox
- `fetch-site.md`: Fetching ad-hoc URLs without creating projects
- `manual-page-evaluation.md`: Running manual AI evaluations on extracted text
- `force-ai-evaluation.md`: Bypassing evaluation cache with Force AI
- `analysis-limits.md`: Global concurrency, workers & rate limits
- `admin-safety.md`: Operational boundaries & prompt modification cautions

### 12. Copilot (`copilot/` - 13 topics)
- `copilot-overview.md`: Copilot assistant capabilities & drawer interface
- `global-and-project-copilot.md`: Global vs Project-scoped Copilot modes
- `ask-a-question.md`: Formulating natural language queries
- `sources-and-citations.md`: Verified documentation citations backing answers
- `navigation-actions.md`: Interactive navigation action buttons
- `suggested-prompts.md`: Interactive follow-up prompt chips
- `pending-actions.md`: Mutation action proposals & confirmation flow
- `confirm-or-cancel-action.md`: Confirming or cancelling pending operations
- `copilot-conversation-history.md`: Project-scoped conversation history
- `delete-conversation.md`: Deleting conversation sessions
- `copilot-data-retention.md`: Session retention & data privacy
- `copilot-limitations.md`: Prohibited operations (no deletion, no passwords)
- `copilot-language-support.md`: Bilingual support (English & German)

### 13. Troubleshooting (`troubleshooting/` - 17 topics)
- `analysis-failed.md`: Resolving pipeline audit failures
- `active-pipeline-run.md`: Resolving active run conflicts
- `no-results-yet.md`: Diagnosing unpopulated score cards
- `slow-analysis.md`: Investigating slow-running audits
- `website-blocks-crawler.md`: Overcoming HTTP 403, Cloudflare & WAF blocks
- `robots-txt.md`: Diagnosing crawl exclusions caused by robots.txt
- `invalid-ssl.md`: Resolving TLS certificate errors
- `pdf-processing-failed.md`: Handling unreadable or password-protected PDFs
- `report-not-ready.md`: Resolving disabled formal report buttons
- `benchmark-not-loading.md`: Troubleshooting benchmark display errors
- `project-not-visible.md`: Finding projects hidden by status filters
- `login-problem.md`: Recovering admin credentials & login troubleshooting
- `session-expired.md`: Recovering from session timeouts
- `permission-problem.md`: Resolving unauthorized access to admin endpoints
- `copilot-no-answer.md`: Handling "no verified help content" responses
- `copilot-wrong-topic.md`: Disambiguating queries with suggested prompts
- `contact-support.md`: Escalating technical issues with logs & run IDs

---

## 5. Navigation Actions Registry

| Action ID | Label | Route Template | Requires Project |
| :--- | :--- | :--- | :--- |
| `open_dashboard` | Open dashboard | `/{locale}/dashboard` | No |
| `open_projects` | Open projects | `/{locale}/projects` | No |
| `open_create_project` | Create project | `/{locale}/projects/new` | No |
| `open_project_overview` | Open project overview | `/{locale}/projects/{project_id}/overview` | Yes |
| `open_project_settings` | Open project settings | `/{locale}/projects/{project_id}/settings` | Yes |
| `open_history` | Open analysis history | `/{locale}/projects/{project_id}/history` | Yes |
| `open_geo_score` | Open GEO score | `/{locale}/projects/{project_id}/geo-score` | Yes |
| `open_recommendations` | Open recommendations | `/{locale}/projects/{project_id}/recommendations` | Yes |
| `open_reports` | Open reports | `/{locale}/projects/{project_id}/reports` | Yes |
| `open_tasks` | Open tasks | `/{locale}/tasks` | No |
| `open_research` | Open research | `/{locale}/projects/{project_id}/research` | Yes |
| `open_benchmarks` | Open benchmarks | `/{locale}/benchmarks` | No |
| `open_create_benchmark` | Create benchmark | `/{locale}/benchmarks/new` | No |
| `open_account` | Open account | `/{locale}/account` | No |
| `open_ai_pipeline_admin` | Open AI pipeline admin | `/{locale}/admin/ai-pipeline` | No |
| `open_site_fetch_admin` | Open site fetch admin | `/{locale}/admin/site-fetch` | No |
| `start_analysis` | Start analysis | `/{locale}/projects/{project_id}/history` | Yes |
| `contact_support` | Open dashboard | `/{locale}/dashboard` | No |
