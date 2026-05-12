"""
Criterion 3 – LOGICAL CORRECTNESS

Evaluates whether the declared services are internally consistent and
logically coherent with the stated business category.

Sub-steps:
  1. score_logical_correctness – single LLM call; no extraction step needed.
"""

import logging
from typing import Any

from services.pipeline.src.flows.llm_scoring._base import BaseCriterion, ScoringContext

logger = logging.getLogger(__name__)


class LogicalCorrectness(BaseCriterion):
    """Scores LOGICAL CORRECTNESS for a given business context."""

    def score_logical_correctness(self, context: ScoringContext) -> float:
        """
        Ask the LLM to check for contradictions or scope mismatches between
        the declared services and the business category.

        Returns:
            Float in [0.0, 1.0].
        """
        system = (
            "You are a logic validation engine. "
            "Respond ONLY with valid JSON — no markdown, no prose."
        )
        user = (
            f"Business category: {context['business_category']}\n"
            f"Services: {context['services']}\n"
            f"Target customers: {context['target_customer_type']}\n"
            f"Domain context: {context['domain_context']}\n\n"
            "Check whether the services are logically consistent with the category "
            "and with each other (no contradictions, realistic scope).\n"
            'Return a JSON object with key "logical_score" (float 0.0–1.0) '
            'and key "issues" (list of strings, empty if none).'
        )
        result = self._call_llm(system, user)
        score = float(result.get("logical_score", 0.0))
        issues = result.get("issues", [])
        if issues:
            logger.debug("Logical issues detected: %s", issues)
        logger.debug("Logical correctness score: %.4f", score)
        return round(min(max(score, 0.0), 1.0), 4)

    def run(self, context: ScoringContext) -> dict[str, Any]:
        """
        Execute the criterion and return a result dict.

        Returns:
            ``{"score": float}``
        """
        score = self.score_logical_correctness(context)
        return {"score": score}
