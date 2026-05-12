"""
Criterion 4 – CONTEXTUAL INTEGRITY

Evaluates the depth and relevance of the semantic relationships between
the business's key data points (services, audience, category, expertise).

Sub-steps (sequential):
  1. extract_relationships     – LLM identifies up to 5 semantic relationships.
  2. score_relationship_depth  – LLM rates how deeply they capture integrity.
"""

import json
import logging
from typing import Any

from services.pipeline.src.flows.llm_scoring._base import BaseCriterion, ScoringContext

logger = logging.getLogger(__name__)


class ContextualIntegrity(BaseCriterion):
    """Scores CONTEXTUAL INTEGRITY for a given business context."""

    def extract_relationships(self, context: ScoringContext) -> list[dict[str, str]]:
        """
        Step 1 – Extract semantic relationships between key data points.

        Returns:
            List of dicts with keys ``subject``, ``relation``, ``object``.
        """
        system = (
            "You are a semantic relationship extractor. "
            "Respond ONLY with valid JSON — no markdown, no prose."
        )
        user = (
            f"Business name: {context['business_name']}\n"
            f"Category: {context['business_category']}\n"
            f"Services: {context['services']}\n"
            f"Target customer type: {context['target_customer_type']}\n"
            f"Core relationship: {context['core_relationship']}\n\n"
            "Identify up to 5 meaningful semantic relationships (e.g. "
            '{"subject": "primary_service", "relation": "targets", "object": "core_relationship"}).\n'
            'Return a JSON object with key "relationships" (list of objects with '
            'keys "subject", "relation", "object").'
        )
        result = self._call_llm(system, user)
        relationships: list[dict[str, str]] = result.get("relationships", [])
        logger.debug("Extracted relationships: %s", relationships)
        return relationships

    def score_relationship_depth(
        self,
        context: ScoringContext,
        relationships: list[dict[str, str]],
    ) -> float:
        """
        Step 2 – Score depth and relevance of the extracted relationships.

        Returns:
            Float in [0.0, 1.0].
        """
        system = (
            "You are a contextual coherence evaluator. "
            "Respond ONLY with valid JSON — no markdown, no prose."
        )
        user = (
            f"Business context: {context['domain_context']}\n"
            f"Relationships: {json.dumps(relationships)}\n\n"
            "Evaluate how deeply and relevantly these relationships capture the "
            "business's contextual integrity.\n"
            'Return a JSON object with key "relationship_depth_score" (float 0.0–1.0) '
            'and key "reasoning" (short string).'
        )
        result = self._call_llm(system, user)
        score = float(result.get("relationship_depth_score", 0.0))
        logger.debug(
            "Relationship depth score: %.4f | reasoning: %s", score, result.get("reasoning")
        )
        return round(min(max(score, 0.0), 1.0), 4)

    def run(self, context: ScoringContext) -> dict[str, Any]:
        """
        Execute the full criterion (extract → score) and return a result dict.

        Returns:
            ``{"score": float, "relationships": list[dict]}``
        """
        relationships = self.extract_relationships(context)
        score = self.score_relationship_depth(context, relationships)
        return {"score": score, "relationships": relationships}
