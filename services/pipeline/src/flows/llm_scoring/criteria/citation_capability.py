"""
Criterion 6 – CITATION CAPABILITY

Evaluates how suitable the business data is as a reliable, citable reference
in AI-generated or SEO content (specificity, verifiability, authority).

Sub-steps:
  1. score_citability – single LLM call; no extraction step needed.
"""

import logging
from typing import Any

from services.pipeline.src.flows.llm_scoring._base import BaseCriterion, ScoringContext

logger = logging.getLogger(__name__)


class CitationCapability(BaseCriterion):
    """Scores CITATION CAPABILITY for a given business context."""

    def score_citability(self, context: ScoringContext) -> float:
        """
        Ask the LLM to assess how citable the business data is.

        Returns:
            Float in [0.0, 1.0].
        """
        system = (
            "You are a content citability evaluator. "
            "Respond ONLY with valid JSON — no markdown, no prose."
        )
        user = (
            f"Business: {context['business_name']}\n"
            f"Category: {context['business_category']}\n"
            f"Domain context: {context['domain_context']}\n"
            f"Core relationship: {context['core_relationship']}\n"
            f"Expertise domain: {context['expertise_domain']}\n\n"
            "Assess how suitable this business data is as a citation in factual, "
            "trustworthy content (consider specificity, verifiability, authority).\n"
            'Return a JSON object with key "citability_score" (float 0.0–1.0) '
            'and key "reasoning" (short string).'
        )
        result = self._call_llm(system, user)
        score = float(result.get("citability_score", 0.0))
        logger.debug(
            "Citability score: %.4f | reasoning: %s", score, result.get("reasoning")
        )
        return round(min(max(score, 0.0), 1.0), 4)

    def run(self, context: ScoringContext) -> dict[str, Any]:
        """
        Execute the criterion and return a result dict.

        Returns:
            ``{"score": float}``
        """
        score = self.score_citability(context)
        return {"score": score}
