"""
Integration test – CONTEXTUAL INTEGRITY

Tests the full two-step flow (extract_relationships → score_relationship_depth)
against the live local qwen/qwen3-14b model.
"""

import pytest

from services.pipeline.src.flows.llm_scoring._base import MODEL_NAME, ScoringContext
from services.pipeline.src.flows.llm_scoring.criteria.contextual_integrity import ContextualIntegrity


@pytest.fixture(scope="module")
def criterion(openai_client):
    return ContextualIntegrity(openai_client, MODEL_NAME)


class TestContextualIntegrity:
    def test_extract_relationships_returns_list(self, criterion, scoring_context: ScoringContext):
        relationships = criterion.extract_relationships(scoring_context)

        print(f"\n[extract_relationships] → {relationships}")

        assert isinstance(relationships, list), "Expected a list of relationships"
        assert len(relationships) > 0, "Expected at least one relationship"
        for rel in relationships:
            assert "subject" in rel and "relation" in rel and "object" in rel, (
                f"Relationship missing required keys: {rel}"
            )

    def test_score_relationship_depth_is_valid_float(
        self, criterion, scoring_context: ScoringContext
    ):
        relationships = criterion.extract_relationships(scoring_context)
        score = criterion.score_relationship_depth(scoring_context, relationships)

        print(f"\n[score_relationship_depth] → {score}")

        assert isinstance(score, float), "Score must be a float"
        assert 0.0 <= score <= 1.0, f"Score {score} is out of [0.0, 1.0] range"

    def test_run_returns_score_and_relationships(self, criterion, scoring_context: ScoringContext):
        result = criterion.run(scoring_context)

        print(f"\n[run] → score={result['score']}  relationships={result['relationships']}")

        assert "score" in result
        assert "relationships" in result
        assert 0.0 <= result["score"] <= 1.0
