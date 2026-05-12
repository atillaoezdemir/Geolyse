"""
Criterion 5 – AUTHORITY SIGNAL

Evaluates the strength and credibility of authority indicators present in
or implied by the business context (certifications, scale, partnerships, etc.).

Sub-steps (sequential):
  1. extract_authority_signals – LLM identifies concrete authority signals.
  2. score_authority_signals   – LLM rates their strength in the industry.
"""

import json
import logging
from typing import Any

from services.pipeline.src.flows.llm_scoring._base import BaseCriterion, ScoringContext

logger = logging.getLogger(__name__)


class AuthoritySignal(BaseCriterion):
    """Scores AUTHORITY SIGNAL for a given business context."""

    def extract_authority_signals(self, context: ScoringContext) -> list[str]:
        """
        Step 1 – Identify up to 5 concrete authority signals from the context.

        Examples: "400 locations across Germany", "affiliated with Continental",
        "TPMS recalibration expertise".

        Returns:
            List of signal strings.
        """
        system = (
            "You are an authority signal extractor. "
            "Respond ONLY with valid JSON — no markdown, no prose."
        )
        user = (
            f"Business: {context['business_name']}\n"
            f"Domain context: {context['domain_context']}\n"
            f"Expertise domain: {context['expertise_domain']}\n\n"
            "Identify up to 5 concrete authority signals present in or implied "
            "by the provided context (e.g. '10+ years experience', 'ISO certified').\n"
            'Return a JSON object with key "signals" (list of strings).'
        )
        result = self._call_llm(system, user)
        signals: list[str] = result.get("signals", [])
        logger.debug("Authority signals: %s", signals)
        return signals

    def score_authority_signals(self, context: ScoringContext, signals: list[str]) -> float:
        """
        Step 2 – Rate the overall strength and credibility of the signals.

        Returns:
            Float in [0.0, 1.0].
        """
        system = (
            "You are a credibility assessment expert. "
            "Respond ONLY with valid JSON — no markdown, no prose."
        )
        user = (
            f"Industry: {context['business_category']}\n"
            f"Authority signals: {json.dumps(signals)}\n\n"
            "Rate the overall strength and credibility of these authority signals "
            "for a business in this industry.\n"
            'Return a JSON object with key "authority_score" (float 0.0–1.0) '
            'and key "reasoning" (short string).'
        )
        result = self._call_llm(system, user)
        score = float(result.get("authority_score", 0.0))
        logger.debug(
            "Authority signal score: %.4f | reasoning: %s", score, result.get("reasoning")
        )
        return round(min(max(score, 0.0), 1.0), 4)

    def run(self, context: ScoringContext) -> dict[str, Any]:
        """
        Execute the full criterion (extract → score) and return a result dict.

        Returns:
            ``{"score": float, "signals": list[str]}``
        """
        signals = self.extract_authority_signals(context)
        score = self.score_authority_signals(context, signals)
        return {"score": score, "signals": signals}
