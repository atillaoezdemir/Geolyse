"""
Integration test – UNIQUE REFERENCE CONTEXT

Tests the full two-step flow (extract_candidate_claims → score_uniqueness)
against the live local qwen/qwen3-14b model.
"""

import pytest

from services.pipeline.src.flows.llm_scoring._base import MODEL_NAME, ScoringContext
from services.pipeline.src.flows.llm_scoring.criteria.unique_reference_context import (
    UniqueReferenceContext,
)


@pytest.fixture(scope="module")
def criterion(openai_client):
    return UniqueReferenceContext(openai_client, MODEL_NAME)


class TestUniqueReferenceContext:
    def test_extract_claims_returns_list(self, criterion, scoring_context: ScoringContext):
        claims = criterion.extract_candidate_claims(scoring_context)

        print(f"\n[extract_candidate_claims] → {claims}")

        assert isinstance(claims, list), "Expected a list of claims"
        assert len(claims) > 0, "Expected at least one claim"
        assert all(isinstance(c, str) for c in claims), "All claims must be strings"

    def test_score_uniqueness_is_valid_float(self, criterion, scoring_context: ScoringContext):
        claims = criterion.extract_candidate_claims(scoring_context)
        score = criterion.score_uniqueness(scoring_context, claims)

        print(f"\n[score_uniqueness] → {score}")

        assert isinstance(score, float), "Score must be a float"
        assert 0.0 <= score <= 1.0, f"Score {score} is out of [0.0, 1.0] range"

    def test_run_returns_score_and_claims(self, criterion, scoring_context: ScoringContext):
        result = criterion.run(scoring_context)

        print(f"\n[run] → score={result['score']}  claims={result['claims']}")

        assert "score" in result
        assert "claims" in result
        assert 0.0 <= result["score"] <= 1.0
