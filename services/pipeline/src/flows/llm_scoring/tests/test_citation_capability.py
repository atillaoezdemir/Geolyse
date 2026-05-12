"""
Integration test – CITATION CAPABILITY

Tests the single-step scoring against the live local qwen/qwen3-14b model.
"""

import pytest

from services.pipeline.src.flows.llm_scoring._base import MODEL_NAME, ScoringContext
from services.pipeline.src.flows.llm_scoring.criteria.citation_capability import CitationCapability


@pytest.fixture(scope="module")
def criterion(openai_client):
    return CitationCapability(openai_client, MODEL_NAME)


class TestCitationCapability:
    def test_score_citability_is_valid_float(self, criterion, scoring_context: ScoringContext):
        score = criterion.score_citability(scoring_context)

        print(f"\n[score_citability] → {score}")

        assert isinstance(score, float), "Score must be a float"
        assert 0.0 <= score <= 1.0, f"Score {score} is out of [0.0, 1.0] range"

    def test_run_returns_score(self, criterion, scoring_context: ScoringContext):
        result = criterion.run(scoring_context)

        print(f"\n[run] → score={result['score']}")

        assert "score" in result
        assert 0.0 <= result["score"] <= 1.0
