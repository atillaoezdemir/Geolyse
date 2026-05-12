"""
Criterion 2 – UNIQUE REFERENCE CONTEXT

Measures how unique and differentiated the business's claims are compared
to typical competitors in the same industry.

Sub-steps (sequential):
  1. extract_candidate_claims – LLM identifies verifiable, distinct claims.
  2. score_uniqueness         – LLM rates differentiation against the industry.
"""

import json
import logging
from typing import Any

from services.pipeline.src.flows.llm_scoring._base import BaseCriterion, ScoringContext

logger = logging.getLogger(__name__)


class UniqueReferenceContext(BaseCriterion):
    """Scores UNIQUE REFERENCE CONTEXT for a given business context."""

    def extract_candidate_claims(self, context: ScoringContext) -> list[str]:
        """
        Step 1 – Extract up to 5 unique, verifiable claims from the context.

        Returns:
            List of claim strings.
        """
        system = (
            "You are a fact-extraction specialist. "
            "Respond ONLY with valid JSON — no markdown, no prose."
        )
        user = (
            f"Business: {context['business_name']}\n"
            f"Domain context: {context['domain_context']}\n"
            f"Core relationship: {context['core_relationship']}\n\n"
            "List up to 5 distinct, verifiable claims this business makes "
            "(e.g. awards, certifications, statistics, unique offerings).\n"
            'Return a JSON object with key "claims" (list of strings).'
        )
        result = self._call_llm(system, user)
        claims: list[str] = result.get("claims", [])
        logger.debug("Extracted claims: %s", claims)
        return claims

    def score_uniqueness(self, context: ScoringContext, claims: list[str]) -> float:
        """
        Step 2 – Score how differentiated the claims are within the industry.

        Returns:
            Float in [0.0, 1.0].
        """
        system = (
            "You are a competitive differentiation analyst. "
            "Respond ONLY with valid JSON — no markdown, no prose."
        )
        user = (
            f"Industry: {context['business_category']}\n"
            f"Claims: {json.dumps(claims)}\n\n"
            "Score how unique and differentiated these claims are compared to "
            "typical competitors in this industry.\n"
            'Return a JSON object with key "uniqueness_score" (float 0.0–1.0) '
            'and key "reasoning" (short string).'
        )
        result = self._call_llm(system, user)
        score = float(result.get("uniqueness_score", 0.0))
        logger.debug("Uniqueness score: %.4f | reasoning: %s", score, result.get("reasoning"))
        return round(min(max(score, 0.0), 1.0), 4)

    def run(self, context: ScoringContext) -> dict[str, Any]:
        """
        Execute the full criterion (extract → score) and return a result dict.

        Returns:
            ``{"score": float, "claims": list[str]}``
        """
        claims = self.extract_candidate_claims(context)
        score = self.score_uniqueness(context, claims)
        return {"score": score, "claims": claims}
