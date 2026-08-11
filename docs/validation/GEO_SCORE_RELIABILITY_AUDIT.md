# GEO Score Reliability and Failure-Semantics Audit

Status: Task 2 complete
Branch: `codex/53-score-validity-audit`
Baseline under audit: `main` at `9d09c83`
Audit date: 2026-08-11

## Executive Conclusion

The score calculation is mechanically reproducible when the content snapshot, rubric,
and model responses are held fixed. It is not yet reproducible as a live-provider
measurement because the Gemini generation configuration and seed are not fixed or
persisted, and no repeated live benchmark was available for this audit.

Five correctness defects were confirmed and fixed on this branch:

1. Historical evaluations for the same page polluted the project average and inflated
   the scored-page count.
2. A latest failed evaluation could leave an older successful score in the project
   aggregate even though the page detail showed the failed latest run.
3. Partial evaluations were exposed to the API and UI as completed.
4. A page was never reconsidered after any successful historical evaluation unless
   `force=True`, even when its extracted content had changed.
5. A non-forced selection could start a duplicate evaluation while the latest evaluation
   was still running.

The current composite remains experimental. This task improves calculation correctness
and failure honesty; it does not validate the score as AI-search visibility, citation
probability, ranking, authority, trust, or traffic impact.

## Scope and Method

The audit traced and exercised:

- criterion parsing and normalization;
- page-score aggregation;
- project-score aggregation;
- repeated and historical page evaluations;
- changed content snapshots;
- provider failure and malformed model output;
- completed, partial, failed, pending, and unavailable report states;
- persisted provenance required for replay;
- sensitivity to content type, crawl coverage, site size, and model behavior.

The empirical checks use the production evaluator and report service with an in-memory
database and controlled fake providers. No live network data is used. This isolates
application behavior from vendor variability.

## Current Formula Registry

### Criterion normalization

For a parsed criterion score `s` and maximum `m`:

```text
if m > 0: normalized = round((s / m) * 100, 2)
if m == 0: normalized = 0.0
if m is missing: normalized = s
```

The `m == 0` behavior is an unresolved semantic choice. Some prompts return `0 / 0`
when no candidate or relationship exists. Treating this as zero interprets "no detected
evidence" as the worst score. Excluding it would interpret the same state as not
applicable. Neither interpretation is benchmarked, so this branch leaves the behavior
unchanged and flags it for Task 3.

### Page score

```text
page_score = round(mean(available normalized criterion scores), 2)
```

- Every available criterion has equal influence.
- `LLMCriterion.weight` exists and is exposed through configuration, but is not used by
  the evaluator.
- Failed criteria are omitted when another criterion succeeds, producing a partial
  score from fewer dimensions.
- Content-type routing determines which criteria are available.

### Project score after this task

```text
latest = one latest evaluation per URL by started_at, then created_at
eligible = latest evaluations with status completed or partial and a non-null score
project_score = round(mean(eligible page scores), 1)
scored_pages = count(eligible pages)
```

This is page-weighted, not content-length-weighted, priority-weighted, or
coverage-adjusted. The result can combine page evaluations from different crawl dates,
models, prompts, and content types.

### Star transform

```text
stars = round(clamp(score, 0, 100) / 20, 1)
```

Stars are presentation only. There are no calibrated quality bands supporting this
transform.

## Measured Audit Cases

| Case | Controlled input | Previous behavior | Result on this branch | Interpretation |
| --- | --- | --- | --- | --- |
| Historical rerun | Page A scores 10 then 90; page B scores 50 | `(10 + 90 + 50) / 3 = 50`, scored pages = 3 | `(90 + 50) / 2 = 70`, scored pages = 2 | Only latest page state contributes |
| Latest failure | Page score 80 followed by a failed run | Project retained 80 while page detail selected the failure | Project score is null, scored pages = 0, page state = failed | No stale successful fallback |
| Partial result | One page with partial score 50 | API reported completed | API and UI report partial; project score remains 50 | State is honest, but partial aggregation remains a policy risk |
| Provider outage | Every provider call raises a timeout | Not previously covered end to end | 11 steps fail, evaluation = failed, score = null, scored criteria = 0 | Failure does not become zero or success |
| Malformed criterion | Coverage output malformed; relationship score = 1/3 | Not previously covered end to end | Evaluation = partial, page score = 33.33 from one criterion | Partial score is available but incomplete |
| Deterministic replay | Same page and controlled responses, repeated 3 times | Not measured | Scores `[23.81, 23.81, 23.81]`; mean 23.81; population variance 0; range 0 | Application calculation is deterministic for fixed responses |
| Content freshness | Successful run, unchanged replay, then changed content | Changed content remained skipped without force | Unchanged content is skipped; changed snapshot is evaluated | Score can follow extracted-content changes |
| Active-run deduplication | Latest evaluation is running | Another non-forced evaluation could start | No second evaluation is selected | Active work is not duplicated |

These cases are executable tests in:

- `tests/api/test_reports_service.py`
- `tests/pipeline/test_llm_evaluator.py`

## Repeated-Run Variance

### What was measured

The exact same persisted-style model outputs were replayed through the production parser
and evaluator three times:

```text
n = 3
scores = 23.81, 23.81, 23.81
mean = 23.81
population variance = 0.00
range = 0.00
```

This proves deterministic arithmetic and parser behavior for the tested fixed responses.
It does not prove live Gemini reproducibility.

### What could not be measured

No `GEMINI_API_KEY` was available in the shell or project `.env`, so a live repeated-run
experiment was not performed. More importantly, the current client sends no explicit
generation config or seed and persists neither. A live result could therefore vary even
when content and prompts are unchanged.

Live-provider reliability remains `unknown`, not zero. Task 3 must measure it with a
frozen dataset, repeated runs, a recorded model/version/configuration, and per-criterion
variance statistics.

## Failure-State Truth Table

| Latest page condition | Page score | API score status | Included in project score | Retry without force |
| --- | --- | --- | --- | --- |
| No evaluation; crawl done with content | null | pending | No | Yes |
| No evaluation; crawl not done | null | not_available | No | Not yet eligible |
| Evaluation running or unknown nonterminal state | null | pending | No | No, to avoid duplicate active work |
| All required steps parsed | numeric | completed | Yes | No if content is unchanged |
| At least one step failed but at least one criterion scored | numeric | partial | Yes, with known risk | No if content is unchanged |
| No criterion produced a score | null | failed | No | Yes |
| Latest run failed after older success | null | failed | No | Yes |
| Latest success exists but current extracted content changed | stale score remains in history | latest status until rerun | Temporarily, until rerun | Yes |

The final row exposes an unavoidable scheduling window: after crawl content changes and
before re-evaluation finishes, the report can still show the previous latest evaluation.
A future score contract should explicitly mark such pages stale.

## Sensitivity and Bias Register

### Content-type sensitivity

The internal classifier changes the criterion set:

| Content type | Criteria included |
| --- | ---: |
| Program description | 6 |
| Admissions | 4 |
| Contact and dates | 2 |
| FAQ | 4 |
| Advising and target-group support | 5 |
| Campus life | 4 |
| News and newsletter | 6 |

A classification change can alter the score without any content edit because a different
set of dimensions enters the mean. Scores across content types are therefore not proven
comparable.

### Partial-result sensitivity

A partial score can be based on one successful criterion while a complete score may be
based on two to six. Including both in the same project mean gives them equal page weight.
This branch exposes `partial` honestly but does not decide whether partial values belong
in the headline aggregate.

### Crawl-coverage and site-size sensitivity

The project score averages only scored pages and does not adjust for total pages. For
example, a project with one scored page out of 100 can display 90, while a fully scored
100-page project can display 80. The first value is not evidence that the first website
is better. `scored_pages` and `total_pages` are returned separately, but no minimum
coverage gate exists.

### Page and content-size sensitivity

Every page has equal project weight. The evaluator uses `first_500_words`, so information
after the extraction boundary cannot affect the score. Short contact pages and long
program pages are judged with different criterion counts and dynamic denominators.

### Language and regional sensitivity

The prompts and output parsers use English field contracts while the evaluated content
may be German, English, Turkish, or mixed. No per-language accuracy, score distribution,
or calibration study exists. The score must not be used for regional or language
visibility comparisons.

### Dynamic-denominator sensitivity

Uniqueness, relationship, and citation-readiness maxima depend on the number of items
the same model first extracts. Extraction errors therefore change both numerator and
denominator. The score can look stable while missing evidence entirely.

## Provenance and Reproduction Audit

### Persisted today

- page URL and content snapshot;
- provider and model string;
- prompt template and rendered prompt;
- step input payload;
- raw response and parsed output;
- score and maximum;
- start/finish timestamps and execution status.

### Missing for reproducible historical interpretation

- explicit rubric/configuration version;
- parser and formula version;
- generation temperature, seed, top-p, and other model settings;
- provider API/model revision beyond a mutable model name;
- crawl run or source snapshot identifier for the project aggregate;
- score aggregation version;
- evidence-policy version;
- calibrated uncertainty or repeated-run statistics;
- accurate trigger provenance: page evaluations currently write `trigger_source="manual"`
  even when launched through the Prefect task.

Persisting raw data is a strong foundation, but it is not sufficient to reproduce a
vendor response or explain why two historical scores differ.

## Confirmed Fixes in Branch #53

1. Project score and scored-page count select one latest evaluation per URL using a
   window function before filtering eligible states.
2. Latest failed or running evaluations no longer fall back to older successful scores
   in the project aggregate.
3. `partial` is a first-class API and frontend status in English, German, and Turkish.
4. The report list displays score status even when a numeric partial score exists.
5. Page selection compares the latest evaluation content snapshot with current extracted
   content and re-evaluates changed pages without requiring `force=True`.
6. Non-forced page selection skips pages whose latest evaluation is still running.
7. Focused tests cover history, duplicate counting, stale fallback, failure, malformed
   output, deterministic replay, and content freshness.

## Remaining Decisions for Task 3 and Task 4

Priority 0:

- Build a frozen, human-labeled benchmark before interpreting the score as an outcome.
- Measure live-provider repeated-run variance; do not infer it from offline replay.
- Remove or qualify visibility, citation, ranking, trust, and forecast claims identified
  in the product claims register.

Priority 1:

- Decide whether partial scores are excluded from the headline project score.
- Define and enforce a minimum crawl and score coverage gate.
- Version prompts, rubrics, parsers, formulas, model configuration, and aggregate inputs.
- Decide whether the unused criterion `weight` field should be removed, renamed, or
  validated before use.
- Define `0 / 0` as negative, not applicable, or extraction failure using ground truth.
- Mark an existing page score stale immediately when the crawl snapshot changes.
- Prevent one project aggregate from silently mixing model/rubric/crawl versions.

Priority 2:

- Validate content-type classification and criterion scores per language and page type.
- Measure extraction errors separately from scoring errors.
- Add distribution, uncertainty, and evidence coverage instead of relying on decimals
  and stars.

## Task 2 Acceptance Assessment

| Requirement | Result |
| --- | --- |
| Repeated-run variance measured | Passed for deterministic offline replay; live-provider variance explicitly unknown |
| Project aggregation verified | Passed with exact historical and latest-run examples |
| Partial, failed, pending, and unavailable evaluated | Passed |
| Double counting and historical contamination checked | Passed; confirmed defect fixed |
| Code defects separated from model uncertainty | Passed |
| Bias and sensitivity documented | Passed; content type, coverage, size, language, and denominator risks recorded |

Task 2 is complete for calculation correctness and offline failure semantics. It does
not confer measurement validity on the score; that requires the Task 3 benchmark.
