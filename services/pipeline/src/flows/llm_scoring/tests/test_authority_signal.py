"""
Integration test – AUTHORITY SIGNAL

Tests the full two-step flow (extract_authority_signals → score_authority_signals)
against the live local qwen/qwen3-14b model.
"""

import pytest

from services.pipeline.src.flows.llm_scoring._base import MODEL_NAME, ScoringContext
from services.pipeline.src.flows.llm_scoring.criteria.authority_signal import AuthoritySignal


@pytest.fixture(scope="module")
def criterion(openai_client):
    return AuthoritySignal(openai_client, MODEL_NAME)


class TestAuthoritySignal:
    def test_extract_signals_returns_list(self, criterion, scoring_context: ScoringContext):
        signals = criterion.extract_authority_signals(scoring_context)

        print(f"\n[extract_authority_signals] → {signals}")

        assert isinstance(signals, list), "Expected a list of signals"
        assert len(signals) > 0, "Expected at least one signal"
        assert all(isinstance(s, str) for s in signals), "All signals must be strings"

    def test_score_authority_signals_is_valid_float(
        self, criterion, scoring_context: ScoringContext
    ):
        signals = criterion.extract_authority_signals(scoring_context)
        score = criterion.score_authority_signals(scoring_context, signals)

        print(f"\n[score_authority_signals] → {score}")

        assert isinstance(score, float), "Score must be a float"
        assert 0.0 <= score <= 1.0, f"Score {score} is out of [0.0, 1.0] range"

    def test_run_returns_score_and_signals(self, criterion, scoring_context: ScoringContext):
        result = criterion.run(scoring_context)

        print(f"\n[run] → score={result['score']}  signals={result['signals']}")

        assert "score" in result
        assert "signals" in result
        assert 0.0 <= result["score"] <= 1.0
