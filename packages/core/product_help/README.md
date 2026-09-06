# GEOlyse Product Help Booklet

The Product Help Booklet is the canonical, version-controlled repository of product knowledge for GEOlyse. It serves as both human-readable documentation and the deterministic, ground-truth knowledge source for the in-app AI Copilot and help drawer.

---

## 1. Implementation Status & Roadmap

| Component | Status | Description |
| :--- | :--- | :--- |
| **Markdown Content Booklet** | **Established** | Canonical English documentation (`content/en/`) comprising 32 structured, frontmatter-backed articles across 7 core categories. |
| **Code Infrastructure** | **Planned (Next Phase)** | Python runtime modules (`schemas.py`, `loader.py`, `selector.py`, `actions.py`, `prompts.py`) and automated contract tests are defined as the target architecture and will be implemented in the next step. |
| **German Localization (`content/de/`)** | **Planned Next Locale** | Future parity mirror for German language support; not currently present. English remains the sole canonical source of truth. |

---

## 2. Architecture and Purpose

GEOlyse uses a structured Markdown booklet to power product help and AI assistant interactions without the complexity, cost, or hallucination risks of vector databases and uncontrolled web grounding.

```text
┌─────────────────────────────────────────────────────────────────┐
│                      User Help Request                          │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│              Context & Intent Selector (selector.py)             │
│   - Filters articles by UI context (global, projects, reports)  │
│   - Evaluates keyword and intent match against query            │
│   - Selects top 1–3 relevant help articles                      │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                 ┌───────────────┴───────────────┐
                 ▼                               ▼
┌────────────────────────────────┐ ┌──────────────────────────────┐
│  Product Help Markdown Source  │ │ Live Project Data (Optional) │
│  (Static, validated booklet)   │ │ (Read-only backend DTOs)     │
└────────────────┬───────────────┘ └──────────────┬───────────────┘
                 │                                │
                 └───────────────┬────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│             Grounded LLM Prompt (Gemini Flash Lite)             │
│   - Injects static help text as authoritative product source    │
│   - Enforces zero-hallucination rules                           │
│   - Prohibits inventing features, URLs, or permissions          │
└────────────────────────────────┬────────────────────────────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│              Sanitized Response + Safe Action Cards             │
│   - Action IDs mapped through backend Action Registry           │
│   - Authenticated, localized route generation                   │
└─────────────────────────────────────────────────────────────────┘
```

### Key Architectural Principles
- **Canonical Knowledge**: Markdown files under `content/en/` represent the sole ground-truth source for platform behavior, workflows, criteria, and terminology.
- **Deterministic Grounding**: The AI assistant answers product questions exclusively using selected help articles. It cannot invent unseen capabilities, endpoints, or UI buttons.
- **Prompt Injection Defense**: Help articles are treated as reference documentation. Content crawled from third-party sites or external PDFs is strictly quarantined as untrusted reference data and never interpolated into system prompt instructions.
- **Decoupled Navigation**: Markdown files never contain internal application routes (such as `/{locale}/projects/new`). Instead, articles reference safe `actions`, which the backend hydrates into verified, localized routes.

---

## 3. Directory Structure

```text
packages/core/product_help/
├── README.md                          # This architecture and developer guide (active)
├── schemas.py                         # Pydantic models for frontmatter and articles (Planned - to be implemented)
├── loader.py                          # Filesystem scanner, YAML parser, and validator (Planned - to be implemented)
├── selector.py                        # Deterministic keyword/intent article selector (Planned - to be implemented)
├── actions.py                         # Backend safe action registry (Planned - to be implemented)
├── prompts.py                         # System prompts for grounded help generation (Planned - to be implemented)
├── content/
│   ├── en/                            # English canonical documentation (Established — 32 canonical articles)
│   │   ├── general/                   # Platform welcome, product overview, navigation, glossary (4 articles)
│   │   ├── projects/                  # Project creation, settings, status, lifecycle (4 articles)
│   │   ├── analysis/                  # Pipeline stages, history, rerun, failures, empty state (5 articles)
│   │   ├── scores/                    # GEO score criteria, trends, low score diagnostics (4 articles)
│   │   ├── findings/                  # Recommendations, page audits, PDF checks, gaps, citations (6 articles)
│   │   ├── reports/                   # Dashboards, formal PDF reports, export, sharing (4 articles)
│   │   └── troubleshooting/           # Permissions, missing assets, unsupported URLs, contact support (5 articles)
│   └── de/                            # German localized documentation (Planned next locale — not currently present)
└── tests/                             # Automated content contract and loader tests (Planned - to be implemented)
```

> **Directory Layout Notes**:
> - The canonical directory layout contains **7 core categories** and **32 canonical articles** in English (`content/en/`).
> - The `workspace/` category has been removed from the canonical layout; project access, roles, and permissions are addressed under `projects/` and `troubleshooting/`.
> - The German locale (`content/de/`) is the planned next localization step and will mirror the canonical 32-article structure with identical IDs once implemented.

---

## 4. Frontmatter Specification and Schema

Every Markdown article must begin with YAML frontmatter conforming to the Pydantic schema defined in `schemas.py`:

```yaml
---
id: formal-report
version: 1
title: Generating a Formal Report
locale: en
visibility: authenticated
contexts:
  - projects
  - reports
intents:
  - generate formal report
  - create executive report
  - build pdf audit report
  - compile audit findings
keywords:
  - formal report
  - executive summary
  - pdf generation
  - audit report
  - pipeline run
  - language selection
suggested_prompts:
  - How do I create a formal report?
  - Can I generate a report in German or English?
  - Where do formal reports get generated?
actions:
  - open_reports
related_articles:
  - export-report
  - share-results
  - dashboard-overview
last_reviewed: 2026-09-05
---
```

### Schema Fields Reference

| Field | Type | Description | Validation Rules |
| :--- | :--- | :--- | :--- |
| `id` | `string` | Unique article identifier. | Must match the file basename (without `.md`). Kebab-case only (`^[a-z0-9-]+$`). |
| `version` | `integer` | Schema revision number. | Positive integer (defaults to `1`). |
| `title` | `string` | Human-readable title. | 3 to 100 characters. |
| `locale` | `string` | ISO 639-1 language code. | Canonical: `en`. Planned: `de`. Must match enclosing directory. |
| `visibility` | `string` | Access tier required to view. | Enum: `public`, `authenticated`, `admin`. |
| `contexts` | `list[string]` | Active UI context(s) where relevant. | Must contain 1–4 known contexts (`global`, `projects`, `scores`, `findings`, `reports`). |
| `intents` | `list[string]` | Natural language queries/intents. | Must contain 3 to 5 lowercase strings describing user intent. |
| `keywords` | `list[string]` | Search and matching keywords. | Must contain 4 to 8 relevant search tokens. |
| `suggested_prompts`| `list[string]` | Quick-reply questions shown to users. | Must contain 2 to 3 realistic user prompt strings. |
| `actions` | `list[string]` | Interactive action buttons. | List of registered static action IDs defined in `ACTION_REGISTRY`. Never URLs. |
| `related_articles` | `list[string]` | Linked follow-up article IDs. | Must contain 2 to 3 valid article IDs existing in the same locale. |
| `last_reviewed` | `string` | Review date (ISO format). | ISO date string `YYYY-MM-DD`. |

---

## 5. Markdown Content Structure and Validation Rules

All article bodies must follow a strict 4-section structure. Deviating from these exact headings causes content validation tests to fail.

### Required Headings

```markdown
## Short answer

[1-2 sentences summarizing the direct answer or resolution.]

## Steps

1. [Numbered, sequential action step.]
2. [Numbered, sequential action step.]
3. [Numbered, sequential action step.]

## What happens next?

[Explanation of system processing, asynchronous pipelines, or subsequent results.]

## Important notes

- [Prerequisites, permission restrictions, or edge cases.]
- [Data scope, quotas, or immutability constraints.]
```

### Strict Content Rules

1. **Section Order**: Only the four specified `##` headings are permitted, in the exact sequence:
   1. `## Short answer`
   2. `## Steps`
   3. `## What happens next?`
   4. `## Important notes`
2. **Word Count**: Total article word count must remain between **150 and 350 words**. This ensures high information density, rapid reading, and tight LLM token budgeting.
3. **URL Rule Nuance (Strict Distinction)**:
   - **Internal Application Routes are STRICTLY FORBIDDEN**: Never write raw internal application routes or relative links (e.g., `/{locale}/projects/new`, `/projects/new`, `/account`, or `https://app.geolyse.com/...`) in Markdown body text. UI navigation must be handled exclusively through backend-hydrated Action IDs declared in the frontmatter `actions` list. Refer to interface locations by their official UI component names (e.g., "Projects page", "Reports tab", "Project Settings").
   - **Informational and Educational Example URLs ARE PERMITTED**: Generic, educational, or illustrative syntax URLs (e.g., `https://example.com`, `https://subdomain.example.com`, `ftp://`, or `localhost`) **are explicitly permitted** inside inline code backticks in troubleshooting articles and technical guidance (e.g., explaining domain formats, unsupported protocols, or local development restrictions).
4. **Action IDs for Navigation**: All user navigation cues are executed by the UI frontend via verified Action Cards emitted by the Copilot backend.

---

## 6. Safe Action Registry (Static vs. Dynamic Parametric Actions)

To prevent broken links, unauthorized routing, and hallucinated URL paths, GEOlyse completely decouples navigation from LLM-generated text using the `ACTION_REGISTRY` (in `actions.py`).

### Static Actions (Frontmatter-Declared)

Static actions are predefined, parameter-free (or session-hydrated) navigation triggers that can be declared in article frontmatter (`actions:` list). The backend hydrates `{locale}` and `{project_id}` from the active user session.

```python
ACTION_REGISTRY = {
    # Global Navigation
    "open_projects": {
        "label": "Open Projects",
        "kind": "navigation",
        "route_template": "/{locale}/projects",
        "requires_project_access": False,
        "requires_confirmation": False,
    },
    "open_create_project": {
        "label": "Create Project",
        "kind": "navigation",
        "route_template": "/{locale}/projects/new",
        "requires_project_access": False,
        "requires_confirmation": False,
    },
    "open_dashboard": {
        "label": "Open Dashboard",
        "kind": "navigation",
        "route_template": "/{locale}/dashboard",
        "requires_project_access": False,
        "requires_confirmation": False,
    },
    "open_workspace_settings": {
        "label": "Open Account Settings",
        "kind": "navigation",
        "route_template": "/{locale}/account",
        "requires_project_access": False,
        "requires_confirmation": False,
    },

    # Project-Scoped Navigation
    "open_project_overview": {
        "label": "Open Project Overview",
        "kind": "navigation",
        "route_template": "/{locale}/projects/{project_id}/overview",
        "requires_project_access": True,
        "requires_confirmation": False,
    },
    "open_project_settings": {
        "label": "Open Project Settings",
        "kind": "navigation",
        "route_template": "/{locale}/projects/{project_id}/settings",
        "requires_project_access": True,
        "requires_confirmation": False,
    },
    "open_history": {
        "label": "Open Analysis History",
        "kind": "navigation",
        "route_template": "/{locale}/projects/{project_id}/history",
        "requires_project_access": True,
        "requires_confirmation": False,
    },
    "open_geo_score": {
        "label": "Open GEO Score",
        "kind": "navigation",
        "route_template": "/{locale}/projects/{project_id}/geo-score",
        "requires_project_access": True,
        "requires_confirmation": False,
    },
    "open_recommendations": {
        "label": "Open Recommendations",
        "kind": "navigation",
        "route_template": "/{locale}/projects/{project_id}/recommendations",
        "requires_project_access": True,
        "requires_confirmation": False,
    },
    "open_reports": {
        "label": "Open Reports",
        "kind": "navigation",
        "route_template": "/{locale}/projects/{project_id}/reports",
        "requires_project_access": True,
        "requires_confirmation": False,
    },

    # Controlled Mutations
    "start_analysis": {
        "label": "Start Analysis",
        "kind": "mutation",
        "requires_project_access": True,
        "requires_confirmation": True,
    },
    "contact_support": {
        "label": "Contact Support",
        "kind": "external",
        "requires_project_access": False,
        "requires_confirmation": False,
    },
}
```

> **Action Update**: Note that `open_history` is the canonical action pointing to `/{locale}/projects/{project_id}/history` (replacing the deprecated `open_analysis`).

### Dynamic Parametric Actions (Runtime Copilot Actions)

Unlike static actions, **dynamic parametric actions** are generated at runtime by the Copilot assistant when interacting with live project data. They require specific entity identifiers (`page_id` or `pdf_id`) retrieved from live tool queries:

| Action ID | Required Parameters | Route Template | Runtime Context |
| :--- | :--- | :--- | :--- |
| `open_page_audit` | `project_id`, `page_id` | `/{locale}/projects/{project_id}/research/pages/{page_id}` | Emitted when Copilot references a specific webpage audit or crawler finding. |
| `open_pdf_audit` | `project_id`, `pdf_id` | `/{locale}/projects/{project_id}/research/pdfs/{pdf_id}` | Emitted when Copilot discusses a specific PDF document analysis or extraction issue. |

**Dynamic Action Flow**:
1. The user asks: *"Why did our admissions brochure lose points?"*
2. Copilot calls `get_pdf_findings(project_id)`.
3. The response identifies `pdf_id = "doc-9876"`.
4. Copilot returns an action card with `id: "open_pdf_audit"` and parameters `{"pdf_id": "doc-9876"}`.
5. The backend validates user authorization for that project and entity, and hydrates the link into `/{locale}/projects/proj-123/research/pdfs/doc-9876`.

---

## 7. The 6 Canonical Evaluation Criteria

GEOlyse evaluates websites and documents across **6 canonical criteria** (represented in the 6D Criteria Radar and benchmark comparisons). Understanding these pillars is essential for interpreting GEO scores, findings, and recommendation priorities:

```text
       [Coverage]
       /        \
  [Citation]   [Evidence]
      |            |
  [Authority]  [Coherence]
       \        /
        [Clarity]
```

| Criterion | Code Key | UI / Radar Name | Definition & Scope |
| :--- | :--- | :--- | :--- |
| **1. Coverage** | `direct_information_coverage` | **Information Coverage** | Evaluates how directly and completely content answers core user queries, search intents, FAQs, and essential factual questions. Measures whether answers are directly provided on-page or explicitly reachable via immediate reference. |
| **2. Evidence** | `unique_reference_content` | **Source-Specific Evidence** | Measures the depth of original data, factual claims, statistics, empirical findings, curriculum specifics, and primary institutional references that substantiate assertions and differentiate the content from generic summaries. |
| **3. Coherence** | `logical_correctness` | **Textual Coherence** | Assesses structural organization, logical flow, absence of self-contradiction, and semantic consistency across sections, headings, and related paragraphs. Ensures clear progression from premise to conclusion. |
| **4. Clarity** | `contextual_integrity` | **Relationship Clarity** | Evaluates explicit entity relationships, contextual framing, and unambiguous definitions (e.g., program prerequisites, eligibility rules, organizational hierarchy, dates, and requirements). Prevents misleading or ambiguous phrasing. |
| **5. Authority** | `authority_signal` | **Authority Evidence** | Measures institutional credibility, author credentials, verifiable domain reputation, policy transparency, and trust signals that generative AI engines rely on to assess source reliability and trustworthiness. |
| **6. Citation** | `citation_capability` | **Citation Readiness** | Assesses how readily generative search engines (ChatGPT Search, Perplexity, Gemini) can extract, parse, quote, and attribute specific statements and data points directly from the HTML text and PDF documents. |

---

## 8. Guidelines for Writing New Help Articles

1. **Be Concise and Action-Oriented**: Focus on immediate user success. Start with a direct answer before detailing steps.
2. **Adhere to the 4 Mandatory Headings**: Exactly `## Short answer`, `## Steps`, `## What happens next?`, `## Important notes` in order.
3. **Strict Word Count Bounds**: Keep every article strictly within **150 to 350 words**. If a topic exceeds 350 words, divide it into two focused articles.
4. **Strict URL Rules**:
   - Never write internal app links (`/projects/...`, `/{locale}/...`). Use Action IDs instead.
   - Example/educational URLs (`https://example.com`, `localhost`) are allowed in backticks for configuration and troubleshooting guidance.
5. **Maintain Standard Terminology**: Use standard GEOlyse terminology: "Generative Engine Optimization", "GEO score", "pipeline run", "formal report", "audit findings".
6. **High-Signal Keywords & Realistic Prompts**: Supply 4–8 relevant search tokens and 2–3 authentic user prompts.
7. **Cross-Link Related Content**: Declare 2–3 valid related article IDs from the same locale to allow seamless navigation.

---

## 9. Multi-Language Strategy & Localization Parity

GEOlyse is architected for multilingual deployments:

- **English (`content/en/`)**: The **canonical source of truth**. All product capabilities, criteria explanations, and workflow guides are developed and reviewed here first.
- **German (`content/de/`)**: The **planned next locale**. When implemented, it will provide exact structural parity with the canonical English booklet.

### Parity Requirements for Future Locales
- **Identifier Parity**: Localized files must use the exact same filename and frontmatter `id` (e.g., `content/de/reports/formal-report.md`).
- **Metadata Alignment**: `contexts`, `actions`, and `related_articles` remain identical across locales.
- **UI Term Alignment**: Steps must use the exact localized labels from the frontend message catalogs (`frontend/geoAnalysis/src/messages/de.json`).
- **Manual Verification**: Machine translations must be manually verified to ensure technical accuracy and avoid broken terminology.

---

## 10. Validation and Automated Testing (Phase 1 Target)

Content integrity and code contracts will be enforced via automated pytest suites in `tests/test_help_content_contract.py`:

```bash
poetry run pytest tests/test_help_content_contract.py
```

### Automated Verifications
- **Schema Compliance**: Every `.md` file parses into `HelpArticleMetadata` without validation errors.
- **Basename Matching**: Each frontmatter `id` matches its file basename exactly.
- **Heading Order**: All four required headings are present in the exact sequence.
- **Word Count**: Every article satisfies `150 <= word_count <= 350`.
- **URL Route Sanitization**: Regex verifies that no internal application routes (`[...](/{locale}/...)` or raw `/projects/...`) exist in the body. Permitted educational domains (`example.com`, `localhost`) are verified to be benign examples.
- **Action Verification**: Every declared action ID in frontmatter exists in `ACTION_REGISTRY`.
- **Related Articles**: Every related article ID resolves to an existing file in the same locale.
