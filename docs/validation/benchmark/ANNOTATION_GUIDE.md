# GEOlyse Benchmark Annotation Guide

Version: `1.0.0-draft`
Applies to: `geo-benchmark-v1.x`

## Annotation Principles

Annotate only evidence present in the frozen extracted content and, for extraction tasks,
the frozen source artifact. Do not browse the source URL, use external institutional
knowledge, or infer what the author probably intended.

The benchmark distinguishes three kinds of truth:

- **Deterministic gold**: exact facts derivable by rule, such as parser fields, source
  hashes, sentence boundaries, explicit dates, and seeded synthetic mutations.
- **Human gold**: subjective judgments consolidated from independent trained annotators.
- **Unknown/disputed**: evidence is insufficient or qualified annotators cannot resolve a
  disagreement without inventing facts.

`unknown` is not negative. `disputed` is not an average label. Neither may be converted
to zero, neutral, pass, or fail.

## Annotation Workflow

1. A curator freezes and hashes the source and extraction without assigning subjective labels.
2. Two annotators label each case independently and cannot see model outputs or each other's work.
3. Automated validation checks enum values, span boundaries, arithmetic, and required rationales.
4. Disagreements are measured before discussion.
5. A third senior annotator adjudicates only the disagreements, using the written rubric.
6. If evidence remains insufficient, the final state is `unknown`; if defensible readings remain,
   the final state is `disputed` with both labels retained.
7. Any rubric clarification increments the guide version and triggers re-annotation review.

Annotators should be fluent in the case language. At least one annotator per case must
have university-content or information-quality expertise. Translation tools may assist
navigation but may not replace a fluent annotator for subjective labels.

## Shared Label Types

```text
LabelState = known | unknown | disputed | not_applicable
EvidenceSpan = {start_char, end_char, exact_text}
Ordinal0To3 = 0 | 1 | 2 | 3
CoverageLabel = full | partial | none
Verdict3 = positive | borderline | negative
```

Every label object includes `state`, `value`, `evidence_spans`, `rationale`, annotator
IDs, guide version, and adjudication status. `value` must be null for `unknown` and may
contain an array of proposed values for `disputed`.

## Gold-Label Schema

The canonical JSON shape is:

```json
{
  "schema_version": "1.0.0",
  "case_id": "geo-0001",
  "annotation_guide_version": "1.0.0",
  "content_classification": {
    "llm_content_type": {"state": "known", "value": "program_description"},
    "crawl_page_type": {"state": "known", "value": "program"},
    "dominant_purpose_spans": []
  },
  "question_generation": {
    "reference_intents": [],
    "minimum_required_intents": [],
    "forbidden_or_unsupported_intents": []
  },
  "coverage": {"question_labels": []},
  "unique_reference_content": {"candidate_spans": []},
  "logical_correctness": {"dimensions": {}, "contradiction_spans": []},
  "contextual_integrity": {"relationships": []},
  "authority_signal": {"dimensions": {}, "evidence_spans": []},
  "citation_capability": {"sentences": []},
  "overall_annotation_state": "adjudicated"
}
```

The production page score is not a gold label. Criterion gold remains independent so a
future aggregation proposal can be tested rather than assumed.

## Content Classification

Annotate both taxonomies independently:

- LLM routing type: exactly one of the seven codes in `CONTENT_TYPES` when a dominant
  university-content purpose is supported.
- Crawl page type: one `PageType` value based on URL, markup, and content evidence.

For mixed pages, select the primary user purpose, not the largest navigation heading.
Use `unknown` when extraction is too sparse to identify a purpose. Use `disputed` when
two purposes are comparably dominant under the current taxonomy. Forced closest-match
model behavior must not erase ambiguity in gold.

## Question Generation

Annotators define intent-level references, not one mandatory wording. Each intent has:

- a canonical intent ID and paraphrases;
- relevance to the page's primary purpose (`required`, `useful`, `unsupported`);
- whether the frozen content can answer it;
- language naturalness and specificity notes.

Judge generated questions on topic relevance, realistic user phrasing, intent diversity,
answerability by this content, and absence of fabricated premises. Lexically different
questions with the same intent are duplicates. A valid question may expose a content gap;
it does not need a full answer in the page.

## Direct Information Coverage

For each frozen question, label:

- `full`: the content directly supplies all material parts of the answer;
- `partial`: it supplies at least one material part but omits another;
- `none`: it does not answer the intent;
- `unknown`: extraction damage or ambiguous wording prevents judgment.

Record exact supporting spans for `full` and `partial`, and the missing information for
`partial` and `none`. Coverage labels are attached to a versioned frozen question set so
question-generation changes cannot silently change the scoring denominator.

## Unique Reference Content

First mark candidate spans, then label each independently:

- `positive`: verifiable data, direct experience, a clearly owned professional stance,
  or a non-obvious source-specific insight;
- `borderline`: potentially distinctive but lacks attribution, precision, or enough context;
- `negative`: generic marketing, common knowledge, names, contacts, course lists, or
  unsupported self-praise.

Do not verify truth on the internet. This criterion measures evidence of source-specific
content, not factual truth or global uniqueness. If global originality would require
external comparison, mark that aspect `unknown`.

## Logical Correctness

Assign 0-2 to the four current dimensions: internal consistency, claim support, logical
flow, and conclusion integrity. Follow the production rubric, including score 1 when no
conclusion exists, but flag this rule for validity analysis rather than treating it as
empirically justified.

Record contradiction, unsupported-claim, non-sequitur, and conclusion spans separately.
Factual accuracy that requires outside knowledge is `unknown`; internal contradiction can
be deterministic when a synthetic mutation was seeded.

## Contextual Integrity

Represent each relationship as:

```text
{type, entity_a, entity_b, evidence_span, explicitness, depth}
```

Allowed production types are Service-to-Problem, Service-to-Outcome,
Institution-to-Context, Service-to-Alternatives, Institution-to-Community,
Claim-to-Evidence, and Other. `explicitness` is `explicit`, `implicit`, or `disputed`.
Only explicit relationships count as extraction gold. Depth is 0 weak, 1 moderate, or
3 strong to mirror the current scoring contract.

## Authority Signal

Label textual evidence for the five current dimensions: voice ownership, specificity of
knowledge, handling of complexity, sourcing behavior, and consistency of register.
Each receives 0-3 plus positive and counter-evidence spans.

This label does not establish real expertise, trustworthiness, institutional authority,
or factual accuracy. Credentials and citations are textual signals unless separately
verified by a future benchmark. Annotators must not upgrade self-assertion based on brand
recognition.

## Citation Capability

Freeze sentence boundaries in the gold artifact. For every sentence, label the four
binary conditions independently: self-contained, semantically complete, attributable,
and citation-ready. Then assign the production verdict: citable, borderline, or not
citable, with 3/1/0 as a derived value.

This is citation readiness, not observed citation probability. A sentence can be ready
to quote and still never appear in an AI answer.

## Disagreement and Agreement

Compute agreement on the independent labels before adjudication:

- nominal classification and verdicts: Cohen's kappa plus raw agreement;
- ordinal criterion scores: quadratic-weighted kappa and Krippendorff's alpha;
- binary sentence attributes: prevalence-adjusted raw agreement, precision, recall, F1,
  and Cohen's kappa;
- evidence spans and extracted relationships: pairwise span/tuple F1 using documented
  overlap and entity-normalization rules;
- generated intent sets: semantic intent matching followed by pairwise set F1.

Report each metric by language, content type, and source format. Do not hide low-agreement
strata inside a global average. Proposed minimums for release are kappa/alpha >= 0.70 for
subjective labels, >= 0.80 for deterministic or tightly specified labels, and span F1 >=
0.75. Below-threshold dimensions remain experimental and require rubric revision or
`disputed` labels.

## Quality Control

- Insert duplicate cases to measure intra-annotator consistency.
- Include seeded positive and negative controls.
- Reject labels whose evidence text does not match the frozen snapshot offsets.
- Re-annotate a stratified 10% sample each minor release.
- Audit class imbalance and annotator drift.
- Keep annotator identities pseudonymous in released artifacts.
- Never expose provider/model identity during human annotation.
