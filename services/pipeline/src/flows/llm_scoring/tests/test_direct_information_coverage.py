"""
Integration test – DIRECT INFORMATION COVERAGE

Tests the full two-step flow (generate_questions → score_coverage) against
the live local qwen/qwen3-14b model.
"""

import pytest

from services.pipeline.src.flows.llm_scoring._base import MODEL_NAME, ScoringContext
from services.pipeline.src.flows.llm_scoring.criteria.direct_information_coverage import (
    DirectInformationCoverage,
)


@pytest.fixture(scope="module")
def criterion(openai_client):
    return DirectInformationCoverage(openai_client, MODEL_NAME)


class TestDirectInformationCoverage:
    def test_generate_questions_returns_list(self, criterion, scoring_context: ScoringContext):
        questions = criterion.generate_questions(scoring_context)

        print(f"\n[generate_questions] → {questions}")

        assert isinstance(questions, list), "Expected a list of questions"
        assert len(questions) > 0, "Expected at least one question"
        assert all(isinstance(q, str) for q in questions), "All questions must be strings"

    def test_score_coverage_is_valid_float(self, criterion, scoring_context: ScoringContext):
        questions = criterion.generate_questions(scoring_context)
        score = criterion.score_coverage(scoring_context, questions)

        print(f"\n[score_coverage] → {score}")

        assert isinstance(score, float), "Score must be a float"
        assert 0.0 <= score <= 1.0, f"Score {score} is out of [0.0, 1.0] range"

    def test_run_returns_score_and_questions(self, criterion, scoring_context: ScoringContext):
        result = criterion.run(scoring_context)

        print(f"\n[run] → score={result['score']}  questions={result['questions']}")

        assert "score" in result
        assert "questions" in result
        assert 0.0 <= result["score"] <= 1.0
