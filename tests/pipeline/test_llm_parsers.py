from __future__ import annotations

from services.pipeline.src.flows.llm_scoring.parsers import (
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
