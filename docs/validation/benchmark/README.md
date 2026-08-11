# GEOlyse Offline Benchmark Dataset Specification

Status: Task 3 design complete
Branch: `codex/53-score-validity-audit`
Baseline: Task 2 commit `a4a4a82`
Initial proposed release: `geo-benchmark-v1.0.0`

## Purpose

This benchmark validates the outputs that the current GEO pipeline actually produces:
content classification, generated questions, coverage, uniqueness, logical correctness,
contextual relationships, textual authority signals, and citation capability. It does
not measure search rank, AI visibility, citation frequency, or traffic.

Normal regression tests consume frozen local artifacts only. They must not fetch a live
website, download a live PDF, call Gemini, or call any other provider. Live collection
and model comparison are separate, explicitly invoked benchmark-maintenance jobs whose
outputs are reviewed and frozen before entering a release.

The product use case is a matched comparison of THWS and peer universities. The benchmark
therefore represents university content types rather than arbitrary websites. Approved
criteria and prompts are external benchmark inputs: the backend versions and replays them
without rewriting them.

## Benchmark Units

The primary unit is a content snapshot, not a URL. A snapshot contains the exact source
bytes or text, extraction result, labels, and provenance needed to replay an evaluation.
Changing source bytes creates a new snapshot ID even when the URL is unchanged.

Each release should contain these artifact classes:

| Artifact | Purpose | Required format |
| --- | --- | --- |
| Frozen HTML | Exercise HTML extraction and both classification layers | UTF-8 `.html` plus SHA-256 |
| Frozen PDF | Exercise PDF extraction, including difficult layouts | Original `.pdf` plus SHA-256 |
| Extracted content | Isolate scoring from extraction changes | Canonical UTF-8 `.txt` and extraction metadata |
| Gold labels | Store deterministic and adjudicated labels | Versioned JSON conforming to the gold schema |
| Recorded model responses | Replay parsers and evaluator behavior | One UTF-8 text or JSON artifact per step and run |
| Expected parsed output | Detect parser regressions | Canonical JSON with stable key ordering |
| Release manifest | Pin every input and contract version | JSON with hashes and benchmark metadata |

## Corpus Composition

Version 1 should target at least 84 primary snapshots: two source formats by seven LLM
content types by three languages by two difficulty levels. Add mixed-language and
adversarial cases without replacing the balanced core.

Required LLM content types:

- `program_description`
- `admissions`
- `contact_dates`
- `faq`
- `advising_target_support`
- `campus_life`
- `news_newsletter`

Required languages are German (`de`), English (`en`), and Turkish (`tr`). Add `mixed`
for bilingual navigation, translated fragments, and documents that change language
mid-page. Language is a corpus stratum, not a proxy for label quality.

The corpus must include:

- short, medium, and content beyond the current 500-word extraction boundary;
- pages whose dominant type is clear and pages with a genuinely ambiguous primary purpose;
- positive, negative, borderline, unknown, and disputed examples for every criterion;
- duplicated boilerplate, near-duplicate claims, and repeated questions;
- explicit contradictions, unsupported claims, weak transitions, and sound controls;
- relationships that are explicit, implicit, absent, and incorrectly inferred;
- textual authority evidence and unsupported self-assertion;
- citable, borderline, and non-citable sentences;
- PDFs with columns, tables, Unicode, missing metadata, empty text, and scanned-image pages;
- malformed and provider-divergent recorded responses for every parser.

Each comparison release also defines an immutable university cohort, institution IDs,
included languages, required content types, page-selection rules, and maximum pages per
content type. Institution names may be pseudonymized in development fixtures, but THWS
and peer cases must remain traceable through controlled provenance for the final audit.
Template-equivalent pages from one institution stay in the same dataset split.

Real institutional material may be used only when redistribution, privacy, and retention
requirements permit it. Otherwise, create representative synthetic snapshots derived
from the same page structures. Remove personal email addresses, phone numbers, student
records, analytics identifiers, and secrets. Record `source_kind` as `licensed_real`,
`redacted_real`, or `synthetic`.

## Proposed Repository Layout

```text
benchmarks/geo/
  releases/v1.0.0/
    manifest.json
    cases/
      geo-0001/
        case.json
        source.html
        extracted.txt
        gold.json
        responses/
          gemini-2.5-flash-lite/run-01/detectContentType.txt
          gemini-2.5-flash-lite/run-01/scoreCoverage.txt
        expected/
          gemini-2.5-flash-lite/run-01/scoreCoverage.json
    schemas/
      case.schema.json
      gold.schema.json
      manifest.schema.json
  CURRENT
```

Large binary releases may live in a versioned artifact store instead of Git, but the
manifest, schemas, small regression fixtures, hashes, and retrieval instructions must
remain in the repository. CI must use a pinned immutable release, never `latest`.

## Case Manifest

Every `case.json` must provide:

```json
{
  "schema_version": "1.0.0",
  "case_id": "geo-0001",
  "snapshot_id": "sha256:<source-hash>",
  "source_kind": "redacted_real",
  "source_format": "html",
  "language": "de",
  "secondary_languages": [],
  "expected_llm_content_type": "program_description",
  "expected_crawl_page_type": "program",
  "difficulty": "standard",
  "source_path": "source.html",
  "extracted_text_path": "extracted.txt",
  "gold_path": "gold.json",
  "source_sha256": "<hex>",
  "extracted_sha256": "<hex>",
  "license": "internal-benchmark-only",
  "contains_personal_data": false,
  "created_at": "2026-08-11T00:00:00Z"
}
```

`expected_llm_content_type` and `expected_crawl_page_type` may be `unknown` or
`disputed`. They are intentionally separate because the heuristic crawl taxonomy in
`PageType` and the seven-type LLM routing taxonomy are different contracts.

## Release Manifest and Provenance

The release manifest pins:

- release ID and semantic version;
- case IDs and SHA-256 hashes for every source, extraction, label, response, and expected output;
- dataset schema and annotation-guide versions;
- extraction implementation commit;
- rubric, prompt, parser, score-formula, and aggregation versions;
- provider, model, model revision when available, and generation configuration for recorded outputs;
- annotator policy version and adjudication status;
- creation date, license class, and superseded release.
- comparison cohort version, institution set, required content types, and page caps;
- exact externally supplied prompt/rubric package and its owner-approved version.

Historical results are reproducible only when both benchmark release and system contract
versions are recorded. A mutable model name by itself is insufficient provenance.

## Versioning Policy

Use semantic versions for immutable releases:

- **Major**: label meaning, taxonomy, rubric, schema, or inclusion policy changes.
- **Minor**: new reviewed cases, languages, page types, or newly adjudicated labels.
- **Patch**: metadata or packaging corrections that do not change labels or source content.

Never edit an issued release. Publish a new release and a machine-readable changelog.
Benchmark reports must identify the release exactly and must not compare scores across
major versions without an explicit bridge study.

## Dataset Splits

Use institution-grouped splits so near-duplicate templates from one institution cannot
leak across partitions:

- `development`: visible labels for prompt and parser development;
- `validation`: visible aggregate results for iteration and release-gate checks;
- `holdout`: labels protected from routine tuning and opened only for scheduled releases.

Stratify each split by source format, language, content type, difficulty, and label
availability. Synthetic perturbations derived from one source must stay in the same split
as their parent.

## Integrity Rules

1. Hash verification runs before evaluation.
2. Any unrecorded network request fails the test immediately.
3. Gold and predicted outputs are stored separately.
4. Missing, unknown, disputed, parser failure, and provider failure remain distinct.
5. Unknown and disputed labels are excluded from correctness denominators but reported as coverage.
6. Deterministic checks never use an LLM judge.
7. LLM-judged comparison uses frozen judge outputs, a pinned judge contract, and human spot checks.
8. Raw model responses are retained so parser changes can be replayed independently of providers.
9. Source extraction is evaluated separately from scoring on canonical extracted text.
10. Each release publishes label coverage and class balance, not only aggregate accuracy.
11. University comparisons use matched content-type and language strata.
12. Missing required strata produce `insufficient_coverage`, never a favorable partial mean.

## Task 3 Deliverables

- This file defines the dataset, corpus, fixture layout, provenance, and release policy.
- `ANNOTATION_GUIDE.md` defines independent annotation and the gold-label schema.
- `OFFLINE_EVALUATION_HARNESS.md` defines metrics, agreement, harness architecture,
  missing tests, and release gates.
