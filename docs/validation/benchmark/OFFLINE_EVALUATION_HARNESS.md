# GEOlyse Offline Evaluation Harness Design

Status: implementation-ready design
Target benchmark: `geo-benchmark-v1.0.0`

## Goals and Non-Goals

The harness must detect extraction, classification, prompt, parser, scoring, and model
regressions using immutable local inputs. It evaluates each pipeline stage independently
before evaluating end-to-end behavior.

It does not turn human labels into proof of AI visibility, use a live provider in normal
tests, or treat an LLM judge as ground truth. Provider capture is an optional maintenance
workflow; all regression runs replay its reviewed outputs offline.

## Architecture

```text
Frozen HTML/PDF
      |
      +--> extraction runner --> extracted text --> extraction metrics
      |
Case + gold labels
      |
      +--> deterministic classifier runner -------> classification metrics
      |
Recorded response store --> ReplayLLMClient --> production evaluator
                                      |                |
                                      |                +--> persisted run snapshot
                                      +--> production parsers
                                                       |
Expected parsed JSON --------------------------------> parser diff
Human gold + predictions ----------------------------> criterion metrics
All stage reports -----------------------------------> release-gate report
```

### Proposed Python modules

```text
packages/core/benchmark/
  schemas.py          # Pydantic v1 case, gold, prediction, and manifest models
  loader.py           # hash validation and split/stratum selection
  replay_client.py    # LLMClient implementation backed by recorded responses
  network_guard.py    # test-only fail-closed network blocker
  matching.py         # spans, intents, entities, and relationship matching
  metrics.py          # deterministic and judged metric implementations
  report.py           # JSON and Markdown reports with denominators
services/pipeline/src/benchmark/
  runners.py          # extraction, parser, criterion, and end-to-end adapters
tests/benchmark/
  test_manifest.py
  test_extractors.py
  test_classifiers.py
  test_parsers.py
  test_criteria.py
  test_evaluator_replay.py
  test_network_is_disabled.py
```

Do not add a database-specific benchmark implementation. The evaluator adapter may use
the existing in-memory SQLite test pattern, while metric computation consumes plain
validated records. This keeps benchmark results portable and makes DB behavior a separate
integration concern.

### Replay contract

`ReplayLLMClient.generate()` resolves a response using:

```text
benchmark_release + case_id + provider + model + run_id + step_code + rendered_prompt_sha256
```

A missing or mismatched response is a hard fixture error, never an empty model response.
The runner verifies the prompt hash before replay so prompt changes cannot accidentally be
tested against stale output. A dedicated parser-only runner bypasses prompt matching to
replay raw response corpora across parser versions.

### Network isolation

Normal benchmark tests set a deny-all socket/request guard and fail on any attempted
network call. No API key is loaded. Live capture uses a separate command, explicit
credentials, rate limits, immutable raw-response output, and cannot run under the normal
pytest marker set.

Suggested commands after implementation:

```bash
poetry run pytest tests/benchmark -m "not live"
poetry run python -m packages.core.benchmark.report --release v1.0.0
poetry run python -m services.pipeline.src.benchmark.capture --release-candidate v1.1.0
```

The capture command is maintenance tooling, not a release test.

## Metric Families

Deterministic and LLM/human-judged outputs are always reported in separate sections.
Every metric includes numerator, denominator, unknown count, disputed count, parser
failure count, and 95% bootstrap confidence interval where sample size permits.

### Deterministic metrics

| Stage | Primary metrics | Required slices |
| --- | --- | --- |
| HTML/PDF extraction | exact hash stability, normalized text character/word recall, heading/title exact match, truncation-boundary accuracy | format, language, layout difficulty |
| Heuristic crawl classification | per-class precision, recall, F1; macro/micro F1; confusion matrix; unknown/abstention rate | language, page type, difficulty |
| Output parsers | parse success/rejection rate, canonical JSON exact match, field accuracy, score arithmetic accuracy, false-accept rate | parser code, mutation family, provider format |
| Evaluator/scoring | exact criterion score, normalized score, status, selected steps, page aggregate, repeated replay variance | content type, complete/partial/failed state |
| Provenance | required-field completeness and prompt/response/hash reproducibility | provider, model, contract version |

Parser false acceptance is a first-class failure: malformed or incomplete responses must
not become a valid score merely because a `TOTAL SCORE` line exists.

### Human-judged and LLM-output metrics

| Criterion | Unit | Metrics |
| --- | --- | --- |
| LLM content classification | snapshot | per-class precision/recall/F1, macro F1, confusion, abstention, weighted confidence calibration |
| Question generation | intent set/question | required-intent recall, unsupported-intent precision, set F1, duplicate rate, mean pairwise semantic similarity, human naturalness/relevance agreement |
| Coverage | question | Full/Partial/None macro F1, ordinal MAE, weighted kappa, support-span precision/recall/F1, score calibration |
| Unique reference content | candidate span | span precision/recall/F1, verdict macro F1, weighted kappa, candidate-count error |
| Logical correctness | dimension | ordinal MAE, weighted kappa, contradiction/unsupported-claim precision/recall/F1, total-score correlation with adjudicated dimensions |
| Contextual integrity | relationship tuple | tuple/type precision/recall/F1, explicitness macro F1, depth MAE and weighted kappa, hallucinated-relationship rate |
| Authority signal | evidence span/dimension | evidence precision/recall/F1, counter-evidence recall, dimension MAE, weighted kappa; no real-world authority claim |
| Citation capability | sentence/attribute | per-attribute precision/recall/F1, verdict macro F1, citable-sentence precision/recall, weighted kappa, count error |

Question semantic matching must use a versioned, reviewed matcher. For release gates,
human intent IDs are authoritative; an optional frozen embedding or judge can propose
matches but cannot silently decide ambiguous cases.

## Agreement, Variance, and Calibration

### Inter-rater agreement

The harness ingests pre-adjudication annotations and computes the agreement measures in
the annotation guide. Release reports show both independent agreement and adjudicated
performance. Adjudication must never overwrite the original labels.

### Variance

Report three separate quantities:

1. **Deterministic replay variance**: repeated execution over identical recorded outputs;
   expected score and parsed-output variance is exactly zero.
2. **Recorded provider variance**: variance, range, and intraclass correlation across
   multiple frozen responses generated from the same case/prompt/configuration.
3. **Cross-model variance**: distribution shift and pairwise disagreement across frozen
   provider/model sets; this is not repeatability and is reported separately.

At least five recorded runs per case are recommended for a provider repeatability study.
The normal regression test still remains fully offline.

### Calibration

Classification `High/Medium/Low` confidence is evaluated only after a versioned numeric
mapping is declared. Report Brier score, expected calibration error, reliability bins,
and accuracy by confidence bucket. Until mapped and calibrated, confidence remains an
ordinal model statement.

For criterion scores, compare predicted normalized scores with adjudicated ordinal or
derived criterion targets using reliability plots, MAE, Spearman correlation, and
calibration slope/intercept where meaningful. Do not calibrate against the current equal-
weight page average as if that average were gold.

## Criterion Validation Strategies

| Existing production criterion/step | Validation strategy |
| --- | --- |
| `detectContentType` | Seven-class gold plus explicit unknown/disputed cases; macro F1 and calibration; compare separately with deterministic `PageClassifier` |
| `generateQuestions` | Intent-set gold, required-intent recall, unsupported-intent precision, duplicate detection, bilingual naturalness review |
| `scoreCoverage` | Frozen questions with Full/Referred/Partial/None labels and exact evidence spans; ordinal and span metrics, plus referral precision (does the cited link really cover the question) |
| `extractCandidateClaims` | Gold source spans and negative controls; extraction precision/recall independent of originality verdict |
| `scoreUniqueness` | Adjudicated positive/borderline/negative labels; weighted agreement and dynamic-denominator diagnostics |
| `scoreLogicalCorrectness` | Seeded deterministic contradictions plus human four-dimension labels; detection and ordinal metrics |
| `extractRelationships` | Gold entity/type/evidence tuples, explicit versus implicit controls, hallucination rate |
| `scoreRelationshipDepth` | Adjudicated depth labels and zero-relationship cases; weighted kappa and denominator behavior |
| `extractAuthoritySignals` | Gold positive/counter-evidence spans across five dimensions; span metrics |
| `scoreAuthoritySignals` | Adjudicated 0-3 dimension labels; MAE/kappa, explicitly limited to textual signals |
| `scoreCitability` | Frozen sentence boundaries, four binary attributes, verdict gold, sentence-level precision/recall |

This table covers all six current scoring criteria and all eleven configured steps.

## Provider and Model Comparison

Compare providers only on the same benchmark release, rendered prompt hashes, generation
configuration policy, and run count. A comparison report includes:

- parse success and contract compliance;
- each criterion metric and slice;
- unknown/abstention and hallucination rates;
- repeated-run variance;
- latency and cost from capture metadata, excluded from quality metrics;
- pairwise disagreement and win/tie/loss against adjudicated labels;
- calibration and regression deltas against the approved model.

Never choose a model using the current overall score alone. A model can reproduce a
biased rubric consistently and still be invalid.

## University Cohort Comparison

THWS and peer universities are evaluated with the same frozen prompt/rubric package and
the same provider/model configuration. The backend treats these prompts as immutable
inputs and does not optimize their wording.

The harness reports each criterion independently by institution, language, source format,
and university content type. For one criterion, compute page results within a matched
content type first, then use an equal macro average across required content types. Publish
the peer median, interquartile range, THWS delta, sample counts, unknown counts, and
coverage. Do not calculate a global university rank or average different criteria
together.

The harness rejects a comparison when prompt hashes, rubric versions, page-selection
rules, language strata, or required content types differ. A missing required stratum is
`insufficient_coverage`; it is not dropped to improve an institution's result.

## Missing-Test Matrix

| Current module | Existing coverage | Missing benchmark coverage | Proposed fixture/test |
| --- | --- | --- | --- |
| `crawler/page_content_extractor.py` | No direct extraction fixture suite | boilerplate removal, fallback roots, 500-word boundary, multilingual Unicode, extraction recall | frozen HTML corpus and golden extracted text |
| `sitemap/pdf_document_service.py` | focused fetch, filename, limit, and simple text tests | columns, tables, scanned/empty pages, metadata, Unicode, multi-page order, extraction recall | frozen PDF corpus; no fetch |
| `classify_pages/parser/page_parser.py` | no dedicated parser tests | JSON-LD, schema, dates, headings, boilerplate, multilingual term features | frozen HTML to `ParsedPage` snapshots |
| `classify_pages/classifier/page_classifier.py` | no benchmark tests | all `PageType` classes, thresholds, ambiguity, conflicts, language slices | deterministic classification gold suite |
| `llm_pipeline/defaults.py` | configuration seeded indirectly | prompt snapshots, step routing by all seven content types, criterion-set changes | prompt/routing contract snapshots |
| `llm_scoring/parsers.py` | one happy-path case for most parsers | malformed, reordered, duplicate, missing, localized, overflow, denominator mismatch, false acceptance | mutation corpus per parser with exact JSON gold |
| `llm_scoring/evaluator.py` | persistence, failure, partial state, replay, freshness, active-run dedupe | all seven routes, dependency failures, 0/0 policy, invalid scores, provenance versions, per-step fixture replay | end-to-end `ReplayLLMClient` suite |
| `llm_scoring/client.py` | no isolated client contract tests | capture metadata, generation configuration, provider response variants | adapter contract tests; live tests separately marked |
| `reports/services.py` | latest-run aggregation and statuses | benchmark release/version mixing, coverage/confidence fields, stale snapshot reporting | report contract tests after score contract exists |
| `tests/fixtures/fake_crawler_output.json` | two minimal HTML-style pages | no representative university, language, PDF, difficult, or negative examples | replace role with versioned benchmark fixtures |
| university comparison layer | not implemented | matched cohorts, page caps, language strata, peer distributions, insufficient coverage | frozen THWS/peer fixtures and per-dimension comparison tests |

## Release Gates

Release gates operate on a pinned validation split and publish holdout results only at
scheduled release points. Thresholds below are initial proposals; baseline values must be
recorded before they become policy.

### Universal gates

- No network access in normal tests.
- 100% manifest/hash/schema validation.
- 100% deterministic replay stability and zero arithmetic variance.
- No missing evidence silently mapped to a score.
- Unknown/disputed label counts and prediction coverage are present in every report.
- No critical-language or content-type slice loses more than 5 percentage points without approval.
- No criterion parser accepts an out-of-range or denominator-inconsistent score.

### Parser changes

- All prior valid fixtures remain canonical-JSON compatible unless a versioned migration is declared.
- Malformed-fixture false-accept rate must not increase; target is 0% for safety mutations.
- Score/status arithmetic and error-state tests pass exactly.
- Parser changes require a parser-version increment and replay of all stored provider responses.

### Rubric changes

- Require annotation-guide review and a major benchmark/rubric version when label meaning changes.
- Inter-rater agreement must meet the annotation thresholds before a dimension becomes non-experimental.
- Criterion MAE/F1 and calibration must improve or stay within a predeclared equivalence margin.
- Recompute, but do not overwrite, historical results under the new rubric version.

### Prompt changes

- Prompt hash and prompt version change together.
- Contract parse success cannot regress.
- Macro F1/required-intent recall may not decrease by more than 2 points overall or 5 points in any protected slice.
- Hallucinated evidence/relationship and unsupported-question rates may not increase.
- At least one frozen repeated-output set is captured and reviewed before approval.

### Provider or model changes

- Compare at least five frozen runs per selected case on the same prompt/configuration.
- No regression beyond the prompt thresholds on any criterion.
- Provider variance, parse failure, abstention, and calibration are reported separately.
- Model/provider/revision/configuration provenance is complete before production use.
- Cost or speed cannot waive a validity or safety gate.

### Score-formula changes

- Derived score changes require a formula-version increment.
- Every case receives old/new criterion and aggregate outputs in the comparison report.
- Missing and not-applicable behavior is explicitly tested.
- An overall aggregation cannot become a release gate until Task 4 demonstrates empirical justification.

## Initial Implementation Backlog

1. Add Pydantic v1 manifest/gold schemas and five small synthetic cases covering all label states.
2. Add the deny-all network fixture and `ReplayLLMClient` keyed by step and prompt hash.
3. Build parser mutation fixtures for all eleven parser codes and enforce score ranges/arithmetic.
4. Add frozen HTML/PDF extraction fixtures with canonical text outputs.
5. Run the two-annotator pilot across all seven content types in German and English, then add Turkish.
6. Implement metric reports with slice denominators, agreement, variance, and calibration.
7. Freeze the first multi-run provider response set outside CI and publish `v1.0.0`.

## Acceptance Check

| Task 3 acceptance criterion | Design location | Status |
| --- | --- | --- |
| Deterministic and LLM-judged outputs have separate metrics | Metric Families | Satisfied |
| Precision, recall, agreement, variance, and calibration are included where applicable | Metric Families; Agreement, Variance, and Calibration | Satisfied |
| Regression tests need no live network | Replay contract; Network isolation | Satisfied |
| Every existing scoring criterion has a validation strategy | Criterion Validation Strategies | Satisfied |
| Unknown/disputed labels remain explicitly unknown | Dataset integrity rules; annotation schema; report denominators | Satisfied |
