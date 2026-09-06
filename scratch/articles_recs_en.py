from __future__ import annotations

RECS_EN = [
    {
        "id": "recommendations-overview",
        "category": "recommendations",
        "metadata": {
            "id": "recommendations-overview",
            "version": 1,
            "title": "Recommendations Dashboard and Optimization Guidance",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "view recommendations",
                "what are recommendations",
                "how to use findings",
                "fix project recommendations",
            ],
            "keywords": [
                "recommendations",
                "tasks",
                "action items",
                "optimization",
                "findings",
                "resolution rate",
            ],
            "suggested_prompts": [
                "What are recommendations in GEOlyse?",
                "How do I navigate the Recommendations dashboard?",
                "Where can I find quick wins for my project?",
            ],
            "actions": ["open_recommendations", "open_tasks"],
            "related_articles": ["recommendation-priority", "recommendation-status", "sorting-and-filtering"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

The Recommendations dashboard provides an actionable backlog of AI-evaluated improvements discovered during pipeline runs, organized by affected URLs, issue priorities, and canonical criteria to systematically boost your generative search engine visibility.

## Steps

1. Select your project and click on the **Recommendations tab** from the sidebar navigation.
2. Review top-level metrics: total fetched pages, pages requiring action, open recommendations, and your overall resolution rate.
3. Switch between view tabs: **All**, **Quick Wins & High Priority**, **Needs Attention**, **Needs Verification**, and **Resolved Archive**.
4. Click on any URL accordion to expand its specific recommendations, diagnostic rationale, and suggested copy snippets.
5. Click **AI Solution Assistant** to inspect generated remediation steps and code snippets ready for insertion into your CMS.

## What happens next?

Addressing items in this view eliminates factual and structural weaknesses, paving the way for higher criterion scores upon your next analysis run.

## Important notes

- Every recommendation links directly to the specific web page or PDF document where the issue was detected during LLM evaluation.
- Recommendations directly influence your 0–100 GEO Score; completing High Priority tasks produces the fastest score recovery.
- Completed and dismissed items move to the Resolved Archive tab, preserving full audit history without cluttering your active work queue.""",
    },
    {
        "id": "recommendation-priority",
        "category": "recommendations",
        "metadata": {
            "id": "recommendation-priority",
            "version": 1,
            "title": "Understanding Recommendation Priority Levels",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "recommendation priority levels",
                "what to fix first",
                "high medium low priority",
                "triage recommendations",
            ],
            "keywords": [
                "priority",
                "high priority",
                "medium priority",
                "low priority",
                "triage",
                "impact",
            ],
            "suggested_prompts": [
                "How does GEOlyse determine recommendation priority?",
                "What makes an issue High Priority?",
                "Should I fix all High Priority items before Medium ones?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["recommendations-overview", "mark-task-done", "low-score"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

GEOlyse categorizes recommendations into High, Medium, and Low priorities based on their direct weighting in your 0–100 GEO Score and their potential to block or enable generative search engine citations.

## Steps

1. Navigate to the **Recommendations panel** within your project.
2. Observe the priority badges beside each task: red for **High**, amber for **Medium**, and blue for **Low**.
3. Filter by **High Priority** to triage critical barriers, such as unindexed text layers in PDFs, missing application deadlines, or absent attribution signals.
4. Work through **Medium Priority** tasks to improve section readability, add descriptive subheadings, and expand module course summaries.
5. Schedule **Low Priority** items for routine maintenance, including secondary schema enrichment and minor styling consistency fixes.

## What happens next?

Focusing on High Priority items rapidly resolves the severe scoring penalties that hold projects in the "Needs Attention" band, delivering maximum return on editorial effort.

## Important notes

- High Priority issues generally represent fundamental extractability or verifiability failures that prevent AI engines from quoting your content.
- Medium and Low items still contribute to institutional authority and should be addressed systematically over time.
- Priorities are computed deterministically during Stage 5 (Synthesis) based on criterion weights and page importance metrics.""",
    },
    {
        "id": "recommendation-status",
        "category": "recommendations",
        "metadata": {
            "id": "recommendation-status",
            "version": 1,
            "title": "Recommendation Lifecycle and Workflow Statuses",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "recommendation statuses",
                "task workflow states",
                "difference between done and dismissed",
                "manage recommendation lifecycle",
            ],
            "keywords": [
                "status",
                "open",
                "done",
                "dismissed",
                "lifecycle",
                "workflow",
            ],
            "suggested_prompts": [
                "What is the difference between Done and Dismissed?",
                "Which statuses are available for recommendations?",
                "Where can I find resolved or dismissed tasks?",
            ],
            "actions": ["open_recommendations", "open_tasks"],
            "related_articles": ["mark-task-done", "dismiss-task", "reopen-task"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Every recommendation progresses through three distinct workflow statuses: **Open** (active task requiring attention), **Done** (marked resolved after applying fixes), and **Dismissed** (intentionally waived as non-applicable).

## Steps

1. In the **Recommendations panel**, inspect the status badge on each recommendation card.
2. Work on **Open** tasks by implementing the suggested changes in your website's content management system.
3. Click **Mark as Done** once you have deployed the remediation to mark the task completed.
4. Click **Dismiss** if a suggestion contradicts deliberate institutional editorial guidelines or architectural constraints.
5. Switch to the **Resolved Archive** tab to review all tasks previously marked Done or Dismissed.

## What happens next?

Marking tasks as Done updates your project resolution rate metric and shifts items into the archive, keeping your team focused exclusively on unresolved findings.

## Important notes

- Marking a task as Done documents team progress, but the underlying GEO Score updates only when a subsequent pipeline run confirms the fix.
- Dismissing an item requires confirmation in a modal dialog and documents that the finding was deliberately rejected.
- You can reopen both Done and Dismissed tasks at any time from the Resolved Archive tab.""",
    },
    {
        "id": "mark-task-done",
        "category": "recommendations",
        "metadata": {
            "id": "mark-task-done",
            "version": 1,
            "title": "Marking Recommendations and Tasks as Done",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "mark task done",
                "complete recommendation",
                "how to mark task resolved",
                "track resolution progress",
            ],
            "keywords": [
                "mark done",
                "completed",
                "task resolution",
                "resolution rate",
                "progress tracking",
                "resolved archive",
            ],
            "suggested_prompts": [
                "How do I mark a recommendation as completed?",
                "What happens to my resolution rate when I mark a task done?",
                "Does marking a task done immediately update my score?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["recommendation-status", "reopen-task", "reanalyze-after-fix"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Marking a recommendation as Done records that you have implemented the requested content or structural change in your source CMS, immediately updating your project resolution rate and transferring the task to the Resolved Archive.

## Steps

1. Navigate to the **Recommendations panel** for your project.
2. Locate the specific page accordion and find the target recommendation item.
3. Verify that the requested remediation (such as adding dates, schema, or missing syllabus details) is published on your live website.
4. Click the **Mark as Done** button (check icon) located on the right side of the recommendation card.
5. Observe the immediate increment in your project's **Resolution Rate** progress bar.

## What happens next?

The task transitions from Open to Done and moves from the active list into the **Resolved Archive** tab. A banner confirms the update.

## Important notes

- Marking a task as Done is a local workflow action; it does not automatically re-crawl or re-score your website.
- To verify your changes and officially increase your GEO Score, trigger a page re-analysis or a full project pipeline run.
- If an analysis run detects that the underlying deficiency persists, the task will be flagged during subsequent synthesis.""",
    },
    {
        "id": "dismiss-task",
        "category": "recommendations",
        "metadata": {
            "id": "dismiss-task",
            "version": 1,
            "title": "Dismissing Non-Applicable Recommendations",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "dismiss recommendation",
                "ignore recommendation",
                "remove task from queue",
                "waive non applicable finding",
            ],
            "keywords": [
                "dismiss",
                "waive",
                "ignore",
                "non-applicable",
                "resolved archive",
                "filter queue",
            ],
            "suggested_prompts": [
                "When should I dismiss a recommendation?",
                "How do I remove a recommendation without fixing it?",
                "Can I restore a dismissed recommendation later?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["recommendation-status", "reopen-task", "recommendations-overview"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Dismissing a recommendation allows you to intentionally waive a suggestion that does not apply to your institutional context, removing it from your active queue while preserving it in the Resolved Archive for future reference.

## Steps

1. Open your project dashboard and navigate to the **Recommendations panel**.
2. Locate the recommendation card you wish to dismiss.
3. Click the **Dismiss** button (ban icon) on the card.
4. Review the confirmation dialog that explains the task will be archived and can be reopened at any time.
5. Click **Dismiss Recommendation** in the modal to confirm the action.

## What happens next?

The recommendation is marked as Dismissed, disappears from the active view, and is cataloged under the Resolved Archive tab.

## Important notes

- Dismissing an item prevents queue clutter when an LLM suggestion conflicts with university brand standards or legal constraints.
- Dismissed items do not contribute to your GEO Score calculation as resolved; unresolved deficits continue to affect criteria scores until the underlying issue is fixed.
- If you change your mind, any dismissed item can be restored to the active queue using the Reopen button.""",
    },
    {
        "id": "reopen-task",
        "category": "recommendations",
        "metadata": {
            "id": "reopen-task",
            "version": 1,
            "title": "Reopening Completed or Dismissed Tasks",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "reopen recommendation",
                "restore dismissed task",
                "reactivate completed task",
                "unarchive recommendation",
            ],
            "keywords": [
                "reopen",
                "restore",
                "reactivate",
                "resolved archive",
                "unarchive",
                "task workflow",
            ],
            "suggested_prompts": [
                "How do I reopen a recommendation I marked as done?",
                "Can I restore an accidentally dismissed recommendation?",
                "Where do I find previously resolved tasks?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["mark-task-done", "dismiss-task", "recommendation-status"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

You can reopen any previously completed or dismissed recommendation at any time by navigating to the Resolved Archive tab and selecting Reopen Task, returning the item to your active Open queue.

## Steps

1. In your project, go to the **Recommendations panel**.
2. Click on the **Resolved Archive** tab located at the top of the recommendation list.
3. Locate the completed or dismissed task you want to reactivate using search or filters.
4. Click the **Reopen Task** button (counter-clockwise arrow icon) on the recommendation item.
5. Return to the **All** or **Needs Attention** tab to confirm that the task is once again active.

## What happens next?

The recommendation status immediately reverts from Done or Dismissed back to Open, and your project resolution rate recalculates accordingly.

## Important notes

- Reopening tasks is useful when content regressions occur after a CMS update or when a previously dismissed finding becomes actionable.
- Reopening a task does not alter historical pipeline run data; it only affects the active task management queue.
- Active tasks reopened in this manner will be prioritized during subsequent editorial review cycles.""",
    },
    {
        "id": "recommendation-evidence",
        "category": "recommendations",
        "metadata": {
            "id": "recommendation-evidence",
            "version": 1,
            "title": "Examining Underlying Evidence and AI Rationale",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "view recommendation evidence",
                "why it matters explanation",
                "inspect llm rationale",
                "underlying citations for task",
            ],
            "keywords": [
                "evidence",
                "rationale",
                "quotes",
                "citations",
                "why it matters",
                "llm feedback",
            ],
            "suggested_prompts": [
                "How do I see why a recommendation was created?",
                "Where can I find the quote from my website that triggered a task?",
                "What is the 'Why it matters' explanation in recommendations?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["evidence", "page-recommendations", "pdf-recommendations"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

GEOlyse provides concrete evidence for every recommendation, pairing diagnostic findings with exact extracted text quotes, affected URLs, and an explicit "Why it matters" explanation of how the issue affects generative engine retrieval.

## Steps

1. Open the **Recommendations panel** for your project.
2. Expand the accordion for the web page or PDF document you wish to examine.
3. Read the **Why it matters** section below the task title to understand the generative search engine implications.
4. Click **View AI Solution Assistant** to inspect the relevant text excerpt identified during scraping.
5. Review the specific criteria tags (such as Evidence, Coverage, or Clarity) linked to the finding.

## What happens next?

Reviewing the exact evidence excerpt enables content editors to locate and correct deficient paragraphs in the CMS without guesswork.

## Important notes

- Diagnostic evidence is generated directly by Stage 4 (LLM Evaluation) based on factual content snapshots extracted from your live URLs.
- If a recommendation cites missing content (such as absent fee schedules), the evidence section highlights the query intent that returned no matching text.
- Evidence snippets can be copied directly to your clipboard using the Copy Snippet button for rapid distribution to editorial teams.""",
    },
    {
        "id": "page-recommendations",
        "category": "recommendations",
        "metadata": {
            "id": "page-recommendations",
            "version": 1,
            "title": "Implementing Page-Specific Recommendations",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "page specific recommendations",
                "fix html web page findings",
                "improve landing page geo",
                "page level action items",
            ],
            "keywords": [
                "page recommendations",
                "html pages",
                "headings",
                "meta tags",
                "faq sections",
                "cms updates",
            ],
            "suggested_prompts": [
                "How do I resolve page-specific recommendations?",
                "Which HTML fixes have the biggest impact on GEO scores?",
                "Can I re-analyze a single page after editing it?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["recommendations-overview", "page-and-pdf-score-impact", "content-gaps"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Page-specific recommendations target concrete on-page improvements for individual HTML URLs—such as adding structured FAQ blocks, implementing proper H1–H3 heading hierarchies, and embedding direct factual answers.

## Steps

1. In the **Recommendations panel**, locate the page accordion matching your target URL.
2. Review the list of open items specifically assigned to that page.
3. Click **AI Solution Assistant** to view suggested HTML markup, paragraph additions, or structured schema snippets.
4. Copy the recommended snippet and paste or adapt it within your website's content management system.
5. Publish the updated web page publicly.
6. Click **Re-analyze Page** in the page header to trigger an isolated re-crawl and evaluation of that specific URL.

## What happens next?

A targeted background worker fetches the updated page, runs LLM scoring across all six criteria, and recalculates the page-level GEO score immediately.

## Important notes

- Targeted single-page re-analysis allows you to verify individual fixes in under two minutes without running a full project crawl.
- Core landing pages and degree program overviews should always be prioritized over supplementary news or blog entries.
- Ensure that updated pages return a clean HTTP 200 status code and are accessible to external crawlers without login barriers.""",
    },
    {
        "id": "pdf-recommendations",
        "category": "recommendations",
        "metadata": {
            "id": "pdf-recommendations",
            "version": 1,
            "title": "Optimizing PDF Documents for AI Search",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "pdf recommendations",
                "optimize pdf documents",
                "fix unreadable pdf files",
                "academic pdf extractability",
            ],
            "keywords": [
                "pdf recommendations",
                "document optimization",
                "ocr",
                "text extractability",
                "handbooks",
                "syllabi",
            ],
            "suggested_prompts": [
                "How do I fix recommendations on PDF documents?",
                "Why are scanned PDFs penalized by GEOlyse?",
                "What makes a PDF document machine-readable for AI engines?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["recommendations-overview", "page-and-pdf-score-impact", "clarity"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

PDF recommendations address formatting, extractability, and metadata deficits in linked document assets—such as module catalogs, examination rules, and admission brochures—ensuring generative engines can parse and cite their text.

## Steps

1. Open the **Recommendations panel** and filter by document type or look for PDF badges in the URL list.
2. Inspect recommendations warning of non-extractable text, missing document titles, or unstructured data tables.
3. Open your source authoring tool (e.g., Word, LaTeX, or Acrobat) and export the document with an active digital text layer.
4. Ensure tables have explicit column headers and that headings follow standard hierarchical styles (Title, Heading 1, Heading 2).
5. Re-upload the improved PDF to your university web server under the identical URL.
6. Mark the task as Done in GEOlyse and schedule a project re-analysis.

## What happens next?

The pipeline's PDF processing stage extracts clean text chunks and table matrices, allowing the LLM evaluator to award full Evidence and Clarity points.

## Important notes

- Purely scanned image PDFs without OCR are virtually unreadable for generative crawlers and severely degrade project scores.
- Providing HTML summary pages that mirror PDF contents is a recommended best practice to maximize discovery speed.
- Retaining stable URLs for updated PDF handbooks prevents broken document references in generative search indexes.""",
    },
    {
        "id": "content-gaps",
        "category": "recommendations",
        "metadata": {
            "id": "content-gaps",
            "version": 1,
            "title": "Identifying and Closing Thematic Content Gaps",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "identify content gaps",
                "close thematic missing content",
                "unanswered user queries",
                "improve coverage with content",
            ],
            "keywords": [
                "content gaps",
                "missing topics",
                "coverage gaps",
                "user intent",
                "admissions faq",
                "curriculum details",
            ],
            "suggested_prompts": [
                "What is a content gap in GEOlyse recommendations?",
                "How do I find out what information is missing from my site?",
                "Which missing topics hurt my GEO score most?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["coverage", "page-recommendations", "recommendation-priority"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Content gap recommendations pinpoint critical topics, student questions, and institutional details that users frequently search for but which are completely absent or insufficiently detailed on your analyzed web pages.

## Steps

1. In the **Recommendations panel**, filter your view by the **Coverage** category.
2. Review recommendations labeled as "Missing Thematic Coverage" or "Content Gap".
3. Note the specific missing topic areas, such as internship requirements, language proficiency levels, or career pathways.
4. Author dedicated, comprehensive sections or FAQ entries answering these missing queries directly on the relevant program pages.
5. Publish the new content in your CMS and mark the corresponding tasks as Done.
6. Run a project re-analysis to confirm that the content gap has been closed.

## What happens next?

Closing content gaps directly boosts your Coverage score, enabling AI engines to cite your official website rather than resorting to external educational forums.

## Important notes

- AI engines synthesize answers from competing domains whenever your official website omits basic details like tuition or deadlines.
- Common academic content gaps include missing prerequisite course lists, lack of semester fee breakdowns, and unclear international transfer rules.
- Adding direct, factual answers in accordion or FAQ formats is the fastest way to resolve content gap tasks.""",
    },
    {
        "id": "citation-signals",
        "category": "recommendations",
        "metadata": {
            "id": "citation-signals",
            "version": 1,
            "title": "Enhancing Citation Signals and Structured Attribution",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "enhance citation signals",
                "improve structured attribution",
                "make content quotable for ai",
                "citation recommendation fixes",
            ],
            "keywords": [
                "citation signals",
                "attribution",
                "schema.org",
                "json-ld",
                "quotation",
                "references",
            ],
            "suggested_prompts": [
                "What are citation signal recommendations?",
                "How do I add structured attribution to my pages?",
                "Why do AI search engines need explicit citation signals?",
            ],
            "actions": ["open_recommendations"],
            "related_articles": ["citation", "authority", "recommendations-overview"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Citation signal recommendations advise you on embedding machine-readable references, structured Schema.org markup, explicit dates, and author credentials so generative engines can confidently quote and link to your website.

## Steps

1. Open the **Recommendations panel** and filter for **Citation** category findings.
2. Identify pages flagged for missing publication dates, lack of author or department attribution, or absent schema markup.
3. Add JSON-LD structured data (such as Course, EducationalOccupationalProgram, or Article schemas) to the page template.
4. Include explicit "Last updated" timestamps and departmental contact info prominently near the top or bottom of the page.
5. Convert generic statements into quotable, standalone factual assertions backed by referenced primary sources.
6. Deploy the changes to your CMS and mark the recommendation as Done.

## What happens next?

Generative search engines ingest these structured signals to verify source authenticity, dramatically increasing the probability of your URL appearing as a clickable citation.

## Important notes

- Generative models such as Perplexity and ChatGPT search prioritize sources that provide explicit timestamps and official institutional attribution.
- JSON-LD schemas provide machine-verifiable metadata that crawlers parse before evaluating natural language content.
- Citation recommendations frequently deliver high returns because minor template modifications improve dozens of pages simultaneously.""",
    },
    {
        "id": "global-tasks",
        "category": "recommendations",
        "metadata": {
            "id": "global-tasks",
            "version": 1,
            "title": "Managing Tasks Across Multiple Projects",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["tasks", "global", "recommendations"],
            "intents": [
                "manage global tasks",
                "tasks across projects",
                "centralized task backlog",
                "view all open recommendations",
            ],
            "keywords": [
                "global tasks",
                "cross-project",
                "backlog",
                "portfolio",
                "multi-project",
                "centralized management",
            ],
            "suggested_prompts": [
                "Where can I see tasks across all my projects?",
                "How does the global Tasks screen work?",
                "Can I filter tasks by project in the centralized view?",
            ],
            "actions": ["open_tasks", "open_recommendations"],
            "related_articles": ["recommendations-overview", "sorting-and-filtering", "recommendation-status"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

The Global Tasks screen aggregates recommendations across all projects in your GEOlyse instance into a single, centralized backlog, allowing administrators to triage and monitor optimization efforts across the entire institution.

## Steps

1. Click **Tasks** in the top-level main sidebar navigation.
2. View cross-project summary metrics: total active projects, combined open recommendations, and portfolio-wide resolution rates.
3. Use the **Project dropdown filter** to focus on a specific university domain or view all projects collectively.
4. Filter by priority to identify High Priority blockers spanning multiple academic faculties or departments.
5. Click on any task item to navigate directly to its detailed page view within the associated project workspace.

## What happens next?

Managing tasks globally ensures institutional consistency, prevents duplicate editorial effort, and helps central teams allocate resources where GEO deficits are most acute.

## Important notes

- Under GEOlyse's single-admin architecture, all configured projects are visible to the administrator in this unified backlog.
- Status updates (Done or Dismissed) performed in Global Tasks synchronize immediately with the respective project recommendations view.
- Global task counts update whenever individual project pipelines complete fresh analysis runs.""",
    },
    {
        "id": "sorting-and-filtering",
        "category": "recommendations",
        "metadata": {
            "id": "sorting-and-filtering",
            "version": 1,
            "title": "Sorting and Filtering Recommendations",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "sort recommendations",
                "filter recommendations",
                "search recommendation tasks",
                "find specific findings",
            ],
            "keywords": [
                "sorting",
                "filtering",
                "search",
                "priority filter",
                "category filter",
                "quick tabs",
            ],
            "suggested_prompts": [
                "How do I filter recommendations by priority?",
                "Can I search for tasks related to a specific URL?",
                "What sorting options are available in the task list?",
            ],
            "actions": ["open_recommendations", "open_tasks"],
            "related_articles": ["global-tasks", "recommendation-priority", "recommendation-status"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

The Recommendations panel offers comprehensive sorting, quick-tab filtering, priority selection, and live text search to help you isolate specific URLs, critical issues, and high-impact quick wins instantly.

## Steps

1. Open the **Recommendations panel** in your project workspace.
2. Click any **Quick Tab** at the top: All Pages, Quick Wins & High Priority, Needs Attention, Needs Verification, or Resolved Archive.
3. Use the **Priority dropdown** to filter recommendations by High, Medium, or Low severity.
4. Type in the **Search field** to filter pages by URL substring, page title, or task description keywords.
5. Use the **Sort dropdown** to arrange items by Highest Priority, Most Recommendations, Newest Analysis, or Page Title.

## What happens next?

The page list refreshes dynamically based on your criteria, allowing you to focus your immediate sprint on the exact subset of findings you need to address.

## Important notes

- Quick Wins isolates pages that possess open High Priority tasks with high estimated score recovery potential.
- Text search searches across both URL paths and the diagnostic rationale text of all associated recommendations.
- Filter selections reset upon page reload unless saved in browser state or navigation parameters.""",
    },
    {
        "id": "reanalyze-after-fix",
        "category": "recommendations",
        "metadata": {
            "id": "reanalyze-after-fix",
            "version": 1,
            "title": "Verifying Optimizations with Re-Analysis",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["recommendations", "tasks", "projects"],
            "intents": [
                "reanalyze after fix",
                "verify recommendations",
                "update score after editing website",
                "recalculate score pipeline",
            ],
            "keywords": [
                "re-analysis",
                "verification",
                "pipeline run",
                "score recalculation",
                "single page analysis",
                "confirm fixes",
            ],
            "suggested_prompts": [
                "Why do I need to re-analyze after fixing recommendations?",
                "How do I verify that my content updates improved my score?",
                "Should I run a single-page analysis or a full project re-run?",
            ],
            "actions": ["open_recommendations", "start_analysis"],
            "related_articles": ["mark-task-done", "score-update-timing", "score-change"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Re-analysis is required after deploying content fixes because GEOlyse evaluates live crawled content; your GEO Score and recommendation statuses update only when the pipeline re-fetches and re-evaluates the modified pages.

## Steps

1. Complete and publish all planned content, structural, or metadata updates on your live public website.
2. For isolated updates to a single URL, click **Re-analyze Page** in the page header of that URL's recommendation accordion.
3. For comprehensive or site-wide updates, navigate to the project header and click **Start Analysis**.
4. Confirm that the pipeline initiates and advances through the extraction, scoring, and synthesis stages.
5. Once the run completes, inspect the **GEO Score tab** to review the score improvement and verify that addressed tasks are archived.

## What happens next?

The pipeline evaluates fresh content snapshots against the six canonical criteria, automatically confirms verified fixes, archives resolved tasks, and updates your composite score.

## Important notes

- Changes made in your CMS or web server have zero impact on GEOlyse metrics until a pipeline run crawls and scores them.
- Single-page re-analysis provides rapid verification in 1–2 minutes, while full project analyses update sitewide aggregates and peer benchmarks.
- If an analysis discovers that a reported issue remains unaddressed, the recommendation remains open or will be re-flagged.""",
    },
]
