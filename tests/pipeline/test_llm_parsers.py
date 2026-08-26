from __future__ import annotations

from flows.llm_scoring.parsers import (
    parse_authority_score,
    parse_candidate_claims,
    parse_citability,
    parse_coverage_score,
    parse_detect_content_type,
    parse_generated_questions,
    parse_logical_correctness,
    parse_relationship_depth,
    parse_relationships,
    parse_uniqueness_score,
)


def test_parse_detect_content_type() -> None:
    result = parse_detect_content_type(
        "CONTENT TYPE: FAQ\nREASONING: It answers common questions.\nCONFIDENCE: High"
    )

    assert result.parse_status == "parsed"
    assert result.parsed_output["content_type"] == "FAQ"
    assert result.summary == "It answers common questions."


def test_parse_generated_questions() -> None:
    result = parse_generated_questions("1. How do I apply?\n2. What are the deadlines?")

    assert result.parse_status == "parsed"
    assert result.parsed_output["questions"] == ["How do I apply?", "What are the deadlines?"]


def test_parse_coverage_score() -> None:
    result = parse_coverage_score(
        """QUESTION 1: How do I apply?
COVERAGE: Partial
REASONING: The page mentions applications.
SCORE: 1
TOTAL SCORE: 10 / 14
STRONGEST AREA: Application basics are covered.
CRITICAL GAP: Deadlines are missing.
RECOMMENDATION: Add deadline details."""
    )

    assert result.parse_status == "parsed"
    assert result.score == 10
    assert result.score_max == 14
    assert result.gaps == ["Deadlines are missing."]
    assert result.recommendations == ["Add deadline details."]


def test_parse_coverage_score_counts_referrals_without_deduction() -> None:
    result = parse_coverage_score(
        """QUESTION 1: How do I apply?
COVERAGE: Referred
REASONING: Links to the application page.
SCORE: 2
QUESTION 2: What are the deadlines?
COVERAGE: Full
REASONING: The page lists both deadlines.
SCORE: 2
TOTAL SCORE: 14 / 14
REFERRED COUNT: 1
STRONGEST AREA: Deadlines are covered inline.
CRITICAL GAP: None
RECOMMENDATION: Keep the links labelled."""
    )

    questions = result.parsed_output["questions"]
    assert result.score == 14
    assert result.parsed_output["referred_count"] == 1
    assert isinstance(questions, list)
    assert questions[0]["coverage"] == "Referred"
    assert questions[0]["score"] == 2
    assert result.gaps == []


def test_parse_coverage_score_derives_referred_count_when_missing() -> None:
    result = parse_coverage_score(
        """QUESTION 1: How do I apply?
COVERAGE: Referred
REASONING: Links to the application page.
SCORE: 2
TOTAL SCORE: 2 / 14
STRONGEST AREA: Applications.
CRITICAL GAP: Deadlines are missing.
RECOMMENDATION: Add deadlines."""
    )

    assert result.parsed_output["referred_count"] == 1


def test_parse_coverage_score_ignores_aggregate_score_for_a_question_without_one() -> None:
    result = parse_coverage_score(
        """QUESTION 1: How do I apply?
COVERAGE: Full
REASONING: It explains the steps.
TOTAL SCORE: 12 / 14
STRONGEST AREA: Applications.
CRITICAL GAP: None
RECOMMENDATION: Keep the links labelled."""
    )

    assert result.parsed_output["questions"] == []
    assert result.score == 12


def test_parse_candidate_claims() -> None:
    result = parse_candidate_claims(
        """CANDIDATE 1: "92% of our graduates are employed within six months."
REASONING: Verifiable data.

CANDIDATE 2: "We recommend starting the visa process in March."
REASONING: Professional stance."""
    )

    candidates = result.parsed_output["candidates"]
    assert result.parse_status == "parsed"
    assert isinstance(candidates, list)
    assert len(candidates) == 2
    assert candidates[1]["reasoning"] == "Professional stance."


def test_parse_candidate_claims_tolerates_markdown_and_bracketed_numbers() -> None:
    result = parse_candidate_claims(
        """**CANDIDATE [1]:** "92% of our graduates are employed within six months."\r
**REASONING:** Verifiable data.\r
\r
- **CANDIDATE [2]:** "We recommend starting the visa process in March."\r
- **REASONING:** Professional stance.\r
"""
    )

    candidates = result.parsed_output["candidates"]
    assert result.parse_status == "parsed"
    assert isinstance(candidates, list)
    assert [candidate["number"] for candidate in candidates] == [1, 2]
    assert candidates[0]["quote"] == '"92% of our graduates are employed within six months."'


def test_parse_uniqueness_score_tolerates_markdown() -> None:
    result = parse_uniqueness_score(
        """**CANDIDATE 1:** "92% of our graduates are employed."
**VERDICT:** Genuinely original
**REASONING:** Specific measured outcome.
**SCORE:** 3
**CANDIDATE COUNT:** 1
**ORIGINAL COUNT:** 1
**TOTAL SCORE:** 3 / 3
**STRONGEST ENTRY:** The employment rate.
**RECOMMENDATION:** Add more measured outcomes."""
    )

    candidates = result.parsed_output["candidates"]
    assert result.parse_status == "parsed"
    assert result.score == 3
    assert isinstance(candidates, list)
    assert candidates[0]["verdict"] == "Genuinely original"


def test_parse_candidate_claims_empty() -> None:
    result = parse_candidate_claims("NO CANDIDATES FOUND")

    assert result.parse_status == "parsed"
    assert result.parsed_output["candidates"] == []


def test_parse_uniqueness_score_zero_zero() -> None:
    result = parse_uniqueness_score(
        """CANDIDATE COUNT: 0
ORIGINAL COUNT: 0
TOTAL SCORE: 0 / 0
STRONGEST ENTRY: None
RECOMMENDATION: Add original findings."""
    )

    assert result.parse_status == "parsed"
    assert result.score == 0
    assert result.score_max == 0


def test_parse_logical_correctness() -> None:
    result = parse_logical_correctness(
        """DIMENSION 1 — INTERNAL CONSISTENCY:
REASONING: It is consistent.
SCORE: 2
TOTAL SCORE: 7 / 8
STRONGEST DIMENSION: INTERNAL CONSISTENCY
CRITICAL ISSUE: None identified
RECOMMENDATION: Add support examples."""
    )

    assert result.parse_status == "parsed"
    assert result.score == 7
    assert result.gaps == []


def test_parse_relationships() -> None:
    result = parse_relationships(
        """RELATIONSHIP 1:
TYPE: Service → Outcome
ENTITIES: Program → career outcomes
QUOTE: The program prepares graduates for security roles.
EXPLICITNESS: Explicit — stated directly
RELATIONSHIP COUNT: 1
MISSING TYPES: Claim → Evidence"""
    )

    relationships = result.parsed_output["relationships"]
    assert result.parse_status == "parsed"
    assert isinstance(relationships, list)
    assert relationships[0]["type"] == "Service → Outcome"


def test_parse_relationship_depth() -> None:
    result = parse_relationship_depth(
        """RELATIONSHIP 1: Program → career outcomes
STRENGTH: Strong — specific, self-contained, citable
REASONING: It connects program and outcome.
SCORE: 3
RELATIONSHIP COUNT: 1
TOTAL SCORE: 3 / 3
STRONGEST RELATIONSHIP: Program to career outcomes.
CRITICAL GAP: Claim → Evidence
RECOMMENDATION: Add evidence."""
    )

    assert result.parse_status == "parsed"
    assert result.score == 3


def test_parse_authority_score() -> None:
    result = parse_authority_score(
        """DIMENSION 1 — Voice Ownership:
BALANCE: Evidence outweighs counter-evidence.
SCORE: 2
TOTAL SCORE: 11 / 15
AUTHORITY PROFILE: Strong sourcing but generic voice.
HIGHEST IMPACT GAP: Specificity of Knowledge
RECOMMENDATION: Add named methods."""
    )

    assert result.parse_status == "parsed"
    assert result.summary == "Strong sourcing but generic voice."


def test_parse_citability() -> None:
    result = parse_citability(
        """SENTENCE 1: THWS offers seven faculties in Franconia.
SELF-CONTAINED: Pass — clear subject
SEMANTICALLY COMPLETE: Pass — complete claim
ATTRIBUTABLE: Pass — named entity
CITATION-READY: Pass — declarative
VERDICT: Citable
SCORE: 3
CITABLE COUNT: 1
BORDERLINE COUNT: 0
TOTAL SENTENCES EVALUATED: 1
TOTAL SCORE: 3 / 3
NORMALIZED SCORE: 100%
DISTRIBUTION: Spread.
BEST CITABLE SENTENCE: THWS offers seven faculties in Franconia.
MOST COMMON FAILURE: None
RECOMMENDATION: Add more citable details."""
    )

    assert result.parse_status == "parsed"
    assert result.score == 3
