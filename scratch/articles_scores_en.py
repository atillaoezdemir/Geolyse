from __future__ import annotations

SCORES_EN = [
    {
        "id": "geo-score-overview",
        "category": "scores",
        "metadata": {
            "id": "geo-score-overview",
            "version": 1,
            "title": "GEO Score Overview and Performance Bands",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects", "global"],
            "intents": [
                "understand geo score scale",
                "what is a good geo score",
                "geo score performance bands",
                "explain overall score rating",
            ],
            "keywords": [
                "geo score",
                "performance bands",
                "composite score",
                "score scale",
                "ai visibility",
                "benchmark",
            ],
            "suggested_prompts": [
                "What is considered a good GEO Score?",
                "How are the GEO Score performance bands defined?",
                "Where can I see my project's overall rating?",
            ],
            "actions": ["open_geo_score", "open_project_overview"],
            "related_articles": ["understand-geo-score", "score-criteria", "low-score"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

The GEO Score is an aggregate rating on a 0–100 scale that quantifies how reliably generative AI search engines—including ChatGPT, Perplexity, and Gemini—can discover, understand, and cite your institution's web pages and academic documents.

## Steps

1. Select your project from the main navigation and open the **GEO Score tab** or **Project Overview**.
2. Examine your overall composite score displayed in the primary metric card.
3. Identify your current performance band: Exceptional (85–100), Strong (70–84), Moderate (50–69), or Needs Attention (below 50).
4. Review the breakdown visualization to see how HTML web pages versus PDF documents contribute to your rating.
5. Check the priority action list beneath the score gauge to identify immediate optimization targets.

## What happens next?

Your composite score guides remediation priorities across the platform. Scores in the Needs Attention band highlight critical extraction or attribution barriers, while scores in Strong or Exceptional bands confirm that your digital assets are primed for direct AI answer inclusion and citations.

## Important notes

- The 0–100 score aggregates multi-criteria LLM evaluations across all discovered HTML pages and parsed PDF document chunks.
- Performance bands provide an instant quality benchmark relative to standard academic search retrieval criteria.
- Scores remain static until a new analysis pipeline completes its synthesis stage; edits to your CMS will not alter the score until a re-analysis runs.""",
    },
    {
        "id": "understand-geo-score",
        "category": "scores",
        "metadata": {
            "id": "understand-geo-score",
            "version": 1,
            "title": "Understand How the GEO Score is Calculated",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "how is geo score calculated",
                "understand geo score calculation",
                "what determines geo score",
                "aggregate score formula",
            ],
            "keywords": [
                "calculation",
                "canonical criteria",
                "llm evaluation",
                "synthesis",
                "aggregation",
                "page weighting",
            ],
            "suggested_prompts": [
                "How does GEOlyse calculate the 0-100 score?",
                "Which factors are combined into the composite score?",
                "How do individual page scores affect the project rating?",
            ],
            "actions": ["open_geo_score", "open_project_overview"],
            "related_articles": ["geo-score-overview", "score-criteria", "score-change"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

The GEO Score is calculated by evaluating crawled web pages and PDF assets across six canonical criteria—Coverage, Evidence, Coherence, Clarity, Authority, and Citation—and aggregating these multi-stage LLM evaluations into a normalized 0–100 composite rating.

## Steps

1. Open your project dashboard and navigate to the **GEO Score tab**.
2. Inspect the **Criteria Contribution Matrix** to view individual scores for each of the six canonical dimensions.
3. Click into individual criteria cards to review page-level scores and underlying LLM reasoning excerpts.
4. Compare the sub-score distribution between HTML web pages and uploaded or linked PDF documents.
5. Check the synthesis summary to understand how individual chunk ratings aggregate into the site-wide composite score.

## What happens next?

Understanding how criteria combine enables you to target the lowest-scoring pillars first, producing rapid improvements in overall generative discoverability and citation frequency.

## Important notes

- The calculation uses deterministic aggregation algorithms applied to multi-criteria evaluations from Stage 4 (LLM Evaluation) of the pipeline.
- Page importance weighting applies to critical institutional pages, ensuring core landing pages carry appropriate weight in the aggregate total.
- The aggregate score updates exclusively upon the completion of Stage 5 (Synthesis Stage) of an analysis run.""",
    },
    {
        "id": "score-criteria",
        "category": "scores",
        "metadata": {
            "id": "score-criteria",
            "version": 1,
            "title": "The 6 Canonical GEO Evaluation Criteria",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "what are the six canonical criteria",
                "geo score evaluation criteria",
                "explain scoring criteria",
                "criteria breakdown",
            ],
            "keywords": [
                "canonical criteria",
                "coverage",
                "evidence",
                "coherence",
                "clarity",
                "authority",
                "citation",
            ],
            "suggested_prompts": [
                "What are the six canonical criteria used by GEOlyse?",
                "How do the criteria reflect generative search engine behavior?",
                "Where can I see the breakdown for each criterion?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["coverage", "evidence", "citation"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

GEOlyse evaluates your digital presence using six canonical criteria: Coverage (answering user queries directly), Evidence (factual grounding with data), Coherence (logical thematic structure), Clarity (formatting and readability), Authority (institutional credentials), and Citation (structured attribution and reference signals).

## Steps

1. Open your project dashboard and select the **GEO Score tab**.
2. View the **Canonical Criteria Breakdown** panel showing individual 0–100 ratings for each of the six dimensions.
3. Inspect **Coverage** to verify whether key student, applicant, or researcher questions are answered directly without ambiguity.
4. Inspect **Evidence** to check for verifiable statistics, dates, accreditation facts, and concrete program data.
5. Check **Coherence** and **Clarity** for semantic headings, logical section flow, and concise, machine-digestible prose.
6. Examine **Authority** and **Citation** to ensure formal institutional attribution, expert authorship, and machine-readable reference markers.

## What happens next?

Deficits identified within any criterion automatically generate targeted recommendations in the Recommendations panel, grouped by priority and affected assets.

## Important notes

- Generative search engines such as ChatGPT and Perplexity rely heavily on all six criteria to select sources for direct quotation.
- Each criterion contributes independently to the overall score calculation, preventing high clarity from masking missing evidence or poor citations.
- Criteria scores apply uniformly across both HTML web pages and parsed PDF documents.""",
    },
    {
        "id": "coverage",
        "category": "scores",
        "metadata": {
            "id": "coverage",
            "version": 1,
            "title": "Criterion 1: Direct Information Coverage",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "what is coverage criterion",
                "improve coverage score",
                "direct information coverage",
                "answer user queries directly",
            ],
            "keywords": [
                "coverage",
                "canonical criteria",
                "information depth",
                "user intent",
                "admissions",
                "curriculum",
            ],
            "suggested_prompts": [
                "What does the Coverage criterion measure?",
                "How can I increase my project's Coverage score?",
                "Why did my page receive a low Coverage rating?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "content-gaps", "evidence"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Coverage measures how thoroughly and directly your web pages and documents answer the core informational needs, questions, and intents of prospective students, researchers, and academic stakeholders without requiring exploratory link clicking.

## Steps

1. Navigate to the **GEO Score tab** and click on the **Coverage** criteria card.
2. Review the list of analyzed pages sorted by lowest Coverage score.
3. Examine the specific questions and user intents that the LLM identified as unaddressed or incomplete on each page.
4. Check whether essential institutional details—such as application deadlines, admission prerequisites, tuition fees, and degree requirements—are explicitly documented.
5. Update your content to provide direct, upfront answers and eliminate superficial marketing prose.

## What happens next?

Enhancing Coverage eliminates content gaps, allowing generative AI engines to formulate comprehensive answers from your text rather than turning to third-party aggregator directories.

## Important notes

- AI engines prioritize pages that directly answer queries in the first two paragraphs over pages that require users to navigate deeper sub-menus.
- Thin pages with minimal body text or pages relying on image banners for information receive low Coverage scores.
- Coverage works in tandem with Evidence; answering a question thoroughly requires including factual data points alongside explanations.""",
    },
    {
        "id": "evidence",
        "category": "scores",
        "metadata": {
            "id": "evidence",
            "version": 1,
            "title": "Criterion 2: Factual Grounding & Verifiable Data",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "what is evidence criterion",
                "improve evidence score",
                "factual grounding",
                "verifiable claims in content",
            ],
            "keywords": [
                "evidence",
                "canonical criteria",
                "facts",
                "data points",
                "statistics",
                "verification",
            ],
            "suggested_prompts": [
                "What makes a good Evidence score in GEOlyse?",
                "How do verifiable facts influence generative AI citations?",
                "Where can I find pages lacking factual evidence?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "coverage", "recommendation-evidence"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Evidence evaluates the factual density of your content, assessing whether qualitative claims are backed by verifiable figures, specific dates, empirical statistics, accredited standards, and concrete program data.

## Steps

1. Open your project dashboard and select the **GEO Score tab**.
2. Click on the **Evidence** card to inspect the factual grounding rating across all analyzed pages and PDFs.
3. Identify pages flagged for unsubstantiated statements, such as vague claims of program excellence without supporting metrics.
4. Add specific empirical data: enrollment figures, graduate employment rates, laboratory equipment specifications, and semester dates.
5. Replace ambiguous terms like "frequently" or "top-ranked" with exact percentages and named accreditation bodies.

## What happens next?

Strengthening factual grounding gives generative search engines verifiable claims they can confidently quote, directly boosting your citation frequency in AI responses.

## Important notes

- AI engines like Perplexity heavily penalize unverified assertions and favor sources containing concrete numbers and dates.
- Academic regulations, module handbooks, and research publications contribute strongly to Evidence scores when parsed as clean text.
- Evidence deficits are frequently paired with high-priority recommendations in the Recommendations panel.""",
    },
    {
        "id": "coherence",
        "category": "scores",
        "metadata": {
            "id": "coherence",
            "version": 1,
            "title": "Criterion 3: Logical Structure & Consistency",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "what is coherence criterion",
                "improve coherence score",
                "logical content structure",
                "information consistency",
            ],
            "keywords": [
                "coherence",
                "canonical criteria",
                "structure",
                "logic",
                "consistency",
                "hierarchy",
            ],
            "suggested_prompts": [
                "How does GEOlyse measure Coherence?",
                "Why is logical structure important for generative engines?",
                "How do I fix contradictory information on my website?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "clarity", "page-recommendations"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Coherence measures the logical progression, thematic consistency, and organizational flow of your content, ensuring that ideas connect naturally and that no contradictory statements exist across sections or linked documents.

## Steps

1. In your project, navigate to the **GEO Score tab** and select **Coherence**.
2. Review pages where the LLM detected narrative disorganization, conflicting requirements, or fragmented topical sections.
3. Organize content into clear thematic sections that guide the reader from general overview to detailed specifications.
4. Audit multi-page workflows (such as application steps or course curricula) to verify that terminology and deadlines remain uniform.
5. Remove conflicting legacy guidelines that contradict current program requirements.

## What happens next?

Improved Coherence prevents AI retrieval systems from generating hallucinated or confusing summaries, ensuring that AI-generated overviews accurately represent your institutional policies.

## Important notes

- LLMs evaluate Coherence by analyzing transition logic and cross-paragraph consistency within each extracted content chunk.
- Fragmented or out-of-order text extracted from complex multi-column HTML layouts can artificially lower Coherence ratings.
- Consistent naming conventions for degrees, faculties, and academic terms significantly boost your cross-page Coherence score.""",
    },
    {
        "id": "clarity",
        "category": "scores",
        "metadata": {
            "id": "clarity",
            "version": 1,
            "title": "Criterion 4: Readability & Formatting",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "what is clarity criterion",
                "improve clarity score",
                "content readability formatting",
                "semantic html headings",
            ],
            "keywords": [
                "clarity",
                "canonical criteria",
                "readability",
                "headings",
                "formatting",
                "typography",
            ],
            "suggested_prompts": [
                "What does the Clarity score evaluate?",
                "How do semantic headings affect my Clarity rating?",
                "Can poor PDF formatting lower my Clarity score?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "coherence", "pdf-recommendations"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Clarity evaluates the readability, syntactic simplicity, and structural formatting of your content, rewarding clean typography, semantic heading hierarchies, bulleted lists, and scannable text that AI parsers can easily digest.

## Steps

1. Select your project and open the **GEO Score tab**, then click **Clarity**.
2. Identify pages flagged for dense, unbroken text blocks, excessive jargon, or missing heading tags.
3. Structure your content with proper semantic HTML tags (H1, H2, H3) rather than stylized generic bold text.
4. Break lengthy paragraphs into bulleted lists, definition tables, and concise question-and-answer sections.
5. Verify that linked PDF documents contain selectable, machine-readable text layers rather than unsearchable image scans.

## What happens next?

High Clarity enables AI scrapers to segment and summarize your key messages accurately without misinterpreting headers as body text or losing context within complex tables.

## Important notes

- Generative models prioritize well-structured, scannable text over convoluted academic jargon when answering user questions.
- Scanned PDFs lacking an OCR text layer receive near-zero Clarity scores because automated parsers cannot read their content.
- Using concise topic sentences at the beginning of each paragraph dramatically enhances both human readability and machine comprehension.""",
    },
    {
        "id": "authority",
        "category": "scores",
        "metadata": {
            "id": "authority",
            "version": 1,
            "title": "Criterion 5: Institutional Expertise & Citations",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "what is authority criterion",
                "improve authority score",
                "institutional expertise signals",
                "academic credentials",
            ],
            "keywords": [
                "authority",
                "canonical criteria",
                "expertise",
                "accreditation",
                "credentials",
                "reputation",
            ],
            "suggested_prompts": [
                "How does GEOlyse assess institutional Authority?",
                "Why are faculty credentials important for GEO scores?",
                "How can I prove domain authority to generative engines?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "citation", "citation-signals"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Authority measures the demonstrated institutional credibility, academic expertise, accreditation pedigree, and research leadership evident throughout your pages and official publications.

## Steps

1. Navigate to the **GEO Score tab** and click on the **Authority** card.
2. Inspect pages flagged for missing author qualifications, absent institutional affiliations, or uncredited policy statements.
3. Add explicit faculty profiles, researcher biographies, academic degrees, and department contact details to program pages.
4. Display official accreditation badges, ministry recognitions, institutional rankings, and research cluster affiliations prominently.
5. Reference peer-reviewed publications, patent records, and industry partnerships connected to academic programs.

## What happens next?

Establishing explicit expertise signals reassures generative engines that your domain is a primary authoritative reference, leading AI models to cite your website as a definitive factual source.

## Important notes

- AI search algorithms weight domain expertise heavily when filtering out unverified student forum posts and third-party content.
- Anonymous program descriptions lacking faculty or departmental ownership score significantly lower in Authority.
- Official institutional subdomains and accredited research center pages provide the strongest baseline Authority signals.""",
    },
    {
        "id": "citation",
        "category": "scores",
        "metadata": {
            "id": "citation",
            "version": 1,
            "title": "Criterion 6: Citation Signals & Structured Attribution",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "what is citation criterion",
                "improve citation score",
                "citation signals structured attribution",
                "ai quotation readiness",
            ],
            "keywords": [
                "citation",
                "canonical criteria",
                "attribution",
                "schema",
                "structured data",
                "references",
            ],
            "suggested_prompts": [
                "What are citation signals in GEOlyse?",
                "How do I make my pages easy for LLMs to cite?",
                "Why is structured attribution important for AI search?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["score-criteria", "authority", "citation-signals"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Citation evaluates how easily generative AI models can attribute, reference, and quote your content, assessing structured schema markup, explicit reference links, publication dates, and quotable factual sentences.

## Steps

1. Select your project and open the **GEO Score tab**, then select **Citation**.
2. Review pages with low citation readiness to identify missing author attributions, absent publication dates, or lack of source links.
3. Implement structured schema metadata (such as Course, Article, and Organization schemas) on key program and research pages.
4. Format primary claims as clear, self-contained sentences that an AI engine can extract directly as quotation snippets.
5. Include explicit external links to verified sources, official government gazettes, and academic partner institutions.

## What happens next?

Strengthening citation signals provides generative engines with verifiable metadata, increasing the likelihood that your content will be credited with clickable footnote links in AI answer engines.

## Important notes

- Generative models require unambiguous attribution signals before citing facts in critical domains like higher education and healthcare.
- Content lacking publication dates or clear copyright attribution is often bypassed in favor of competing sources with timestamps.
- Citation readiness is strongly correlated with overall recommendation task resolution in the Recommendations panel.""",
    },
    {
        "id": "low-score",
        "category": "scores",
        "metadata": {
            "id": "low-score",
            "version": 1,
            "title": "Diagnosing and Resolving a Low GEO Score",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "fix low geo score",
                "why is my score low",
                "improve poor score",
                "low score troubleshooting",
            ],
            "keywords": [
                "low score",
                "score improvement",
                "canonical criteria",
                "recommendations",
                "coverage gaps",
                "missing evidence",
            ],
            "suggested_prompts": [
                "Why is my project GEO Score below 50?",
                "Which criteria should I remediate first to raise my score?",
                "How do I prioritize fixes for a low score?",
            ],
            "actions": ["open_recommendations", "open_geo_score"],
            "related_articles": ["understand-geo-score", "recommendations-overview", "recommendation-priority"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

A low GEO Score (typically below 50 out of 100) indicates significant deficiencies across one or more canonical criteria—most commonly inadequate query coverage, missing factual evidence, unreadable PDF documents, or absent citation markup.

## Steps

1. Open the **GEO Score tab** to identify which of the six canonical criteria scored lowest.
2. Check **Coverage** and **Evidence** first; weak scores here indicate thin content, missing admissions data, or unbacked claims.
3. Check **Clarity** to detect unextractable scanned PDFs or broken heading hierarchies that prevent machine comprehension.
4. Navigate to the **Recommendations panel** and apply the **High Priority** filter to review critical remediation tasks.
5. Implement the recommended text and metadata updates in your content management system.
6. Trigger a re-analysis from the project header once updates are live on your website.

## What happens next?

The pipeline re-evaluates the updated assets against all six canonical criteria, recalculates the composite score, and archives resolved recommendations from the active queue.

## Important notes

- Deficits in Coverage and Evidence typically cause the sharpest score drops because AI search engines prioritize direct, factual answers.
- Uploading scanned PDFs without an OCR text layer severely degrades both Clarity and Citation scores across the entire project.
- Score changes appear only after a new analysis pipeline completes; manual edits require a re-analysis run to take effect.""",
    },
    {
        "id": "score-change",
        "category": "scores",
        "metadata": {
            "id": "score-change",
            "version": 1,
            "title": "Understanding Why GEO Scores Change",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "why did my score change",
                "score dropped after analysis",
                "score fluctuation reasons",
                "compare score runs",
            ],
            "keywords": [
                "score change",
                "score drop",
                "fluctuation",
                "re-analysis",
                "crawl expansion",
                "content updates",
            ],
            "suggested_prompts": [
                "Why did my GEO Score change after the last run?",
                "What caused my score to drop unexpectedly?",
                "How do new crawled URLs affect my overall score?",
            ],
            "actions": ["open_geo_score", "open_history"],
            "related_articles": ["score-history", "score-update-timing", "reanalyze-after-fix"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

GEO Score changes between analysis runs reflect modifications to your website content, alterations in crawl scope (such as discovering low-quality subpages), or the successful implementation of high-priority recommendations.

## Steps

1. Open your project dashboard and select the **GEO Score tab**.
2. Click on the **Score History** card to view the score delta between the latest run and earlier analyses.
3. Navigate to **Analysis History** to compare the number of crawled URLs and PDFs between consecutive runs.
4. Check whether newly included URL paths introduced thin pages, placeholder templates, or unformatted PDF files.
5. Review the **Recommendations panel** to confirm whether previously resolved tasks were verified or reopened.

## What happens next?

Analyzing score deltas allows you to verify that content enhancements achieved the intended score improvement and helps diagnose when newly crawled pages dilute your aggregate score.

## Important notes

- Expanding crawl limits can temporarily lower your overall score if the crawler discovers unoptimized archives or administrative notices.
- Content updates that remove dates, statistics, or faculty names can trigger an immediate drop in Evidence and Authority scores.
- Unfinished or aborted pipeline runs do not update the score or affect the historical trend graph.""",
    },
    {
        "id": "score-history",
        "category": "scores",
        "metadata": {
            "id": "score-history",
            "version": 1,
            "title": "Tracking Score History and Progress Trends",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "track score history",
                "view historical progress",
                "score evolution over time",
                "compare previous runs",
            ],
            "keywords": [
                "score history",
                "timeline",
                "trend graph",
                "progress",
                "historical runs",
                "audit trail",
            ],
            "suggested_prompts": [
                "Where can I see the historical score trend for my project?",
                "How do I compare my current score against past audits?",
                "Can I see criterion scores from earlier analysis runs?",
            ],
            "actions": ["open_history", "open_geo_score"],
            "related_articles": ["score-change", "score-update-timing", "geo-score-overview"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Score History tracks the longitudinal evolution of your project's composite GEO Score and individual criteria ratings across all completed pipeline runs, providing an audit trail of your optimization efforts.

## Steps

1. Open your project dashboard and navigate to the **Analysis History tab** or select **Score History** from the GEO Score view.
2. Examine the interactive timeline chart displaying composite scores plotted across previous audit dates.
3. Click on any historical pipeline run node to view the full criteria breakdown captured at that specific point in time.
4. Compare score trends against milestones, such as major website redesigns or recommendation remediation sprints.
5. Export historical audit data via the Reports tab for stakeholder presentations and executive reporting.

## What happens next?

Reviewing historical curves demonstrates return on investment for content optimization sprints and pinpoints exactly when architectural regressions occurred.

## Important notes

- Every point on the history timeline corresponds to a completed pipeline run that successfully finished Stage 5 (Synthesis).
- Failed, cancelled, or aborted runs do not generate historical score points and are excluded from trend calculations.
- Historical data is permanently retained within your project workspace and cannot be overwritten by subsequent analyses.""",
    },
    {
        "id": "score-update-timing",
        "category": "scores",
        "metadata": {
            "id": "score-update-timing",
            "version": 1,
            "title": "When and How GEO Scores Update",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "when do scores update",
                "why did score not change immediately",
                "score update timing",
                "pipeline completion score",
            ],
            "keywords": [
                "update timing",
                "synthesis stage",
                "pipeline completion",
                "recalculation",
                "re-analysis",
                "fresh metrics",
            ],
            "suggested_prompts": [
                "Why hasn't my score updated after editing my website?",
                "At what stage of the pipeline are scores calculated?",
                "How long does it take for a score update to appear?",
            ],
            "actions": ["open_history", "start_analysis"],
            "related_articles": ["score-change", "score-history", "reanalyze-after-fix"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

GEO Scores do not update in real time when you edit your external website; scores update exclusively upon the successful completion of Stage 5 (Synthesis Stage) of a GEOlyse analysis pipeline run.

## Steps

1. Make and publish your content, formatting, or metadata changes on your public website or CMS.
2. Open your GEOlyse project dashboard and verify that no other analysis run is currently active.
3. Click **Start Analysis** in the project header or trigger a targeted page analysis from the Recommendations tab.
4. Monitor pipeline execution through its five sequential stages: Discovery, Extraction, PDF Processing, LLM Evaluation, and Synthesis.
5. Refresh the **GEO Score tab** once the pipeline status transitions to Completed.

## What happens next?

During Stage 5, the synthesis worker aggregates individual page scores, weights asset contributions, recalculates criteria ratings, and writes fresh metrics to the database.

## Important notes

- Edits in your external CMS or web server have zero impact on GEOlyse dashboards until a crawler re-fetches and evaluates the pages.
- If a pipeline run fails or is cancelled before Stage 5 finishes, the previous score remains active and unaffected.
- Full project runs take between 5 and 25 minutes depending on crawl limits, document count, and OCR requirements.""",
    },
    {
        "id": "page-and-pdf-score-impact",
        "category": "scores",
        "metadata": {
            "id": "page-and-pdf-score-impact",
            "version": 1,
            "title": "Weighting and Score Impact of Pages and PDFs",
            "locale": "en",
            "visibility": "authenticated",
            "contexts": ["scores", "projects"],
            "intents": [
                "page and pdf score impact",
                "how do pdfs affect geo score",
                "asset weighting in overall score",
                "pdf evaluation impact",
            ],
            "keywords": [
                "pdf impact",
                "page weighting",
                "asset balance",
                "chunk scoring",
                "ocr",
                "document evaluation",
            ],
            "suggested_prompts": [
                "How do PDF documents influence my overall GEO Score?",
                "Are HTML web pages weighted more heavily than PDFs?",
                "Why did an unreadable PDF pull down my project rating?",
            ],
            "actions": ["open_geo_score", "open_recommendations"],
            "related_articles": ["page-recommendations", "pdf-recommendations", "understand-geo-score"],
            "last_reviewed": "2026-09-05",
        },
        "body": """## Short answer

Both HTML web pages and parsed PDF documents contribute directly to your composite GEO Score, with asset weighting determined by content depth, extracted chunk volume, and document relevance to user search queries.

## Steps

1. In your project dashboard, open the **GEO Score tab** and locate the **Asset Contribution** panel.
2. Review the comparative score cards for HTML Pages versus PDF Documents.
3. Check the total number of evaluated HTML pages compared to the number of parsed and OCR-processed PDF files.
4. Identify underperforming PDF assets that lack selectable text or contain untagged tables.
5. Prioritize remediating high-traffic module handbooks, examination regulations, and admissions brochures that carry substantial evaluation weight.

## What happens next?

Optimizing both HTML and PDF assets ensures that AI engines retrieving institutional brochures or course handbooks encounter machine-readable, authoritative text.

## Important notes

- In academic environments, PDFs often house critical factual evidence (curricula, prerequisites, fee tables) and thus carry high evaluation weight.
- A single corrupted or non-OCR scanned PDF can significantly reduce Clarity and Evidence scores across the entire project.
- The pipeline processes PDFs through dedicated text extraction and OCR stages before submitting chunks to multi-criteria LLM evaluation.""",
    },
]
