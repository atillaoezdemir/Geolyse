"""
Criterion 1 – DIRECT INFORMATION COVERAGE

Measures how comprehensively the available business context answers the key
questions a prospective customer would ask.

Sub-steps (sequential):
  1. generate_questions  – LLM derives 5 critical customer questions.
  2. score_coverage      – LLM scores how well the context answers them.
"""

import json
import logging
from typing import Any

from services.pipeline.src.flows.llm_scoring._base import BaseCriterion, ScoringContext

logger = logging.getLogger(__name__)


class DirectInformationCoverage(BaseCriterion):
    """Scores DIRECT INFORMATION COVERAGE for a given business context."""

    def generate_questions(self, context: ScoringContext) -> list[str]:
        """
        Step 1 – Ask the LLM to produce 5 critical customer questions.

        Returns:
            List of question strings (may be empty on LLM failure).
        """
        system = (
            "You are an expert business analyst. "
            "Respond ONLY with valid JSON — no markdown, no prose."
        )
        user = (
            f"Business: {context['business_name']}\n"
            f"Industry: {context['business_category']}\n"
            f"Services: {context['services']}\n\n"
            "Generate exactly 5 critical questions a prospective customer would ask "
            "about this business and its services.\n"
            'Return a JSON object with a single key "questions" whose value is a list of 5 strings.'
        )
        result = self._call_llm(system, user)
        questions: list[str] = result.get("questions", [])
        logger.debug("Generated questions: %s", questions)
        return questions

    def score_coverage(self, context: ScoringContext, questions: list[str]) -> float:
        """
        Step 2 – Score how completely the context answers the generated questions.

        Returns:
            Float in [0.0, 1.0].
        """
        system = (
            "You are an information completeness evaluator. "
            "Respond ONLY with valid JSON — no markdown, no prose."
        )
        user = (
            "--- BUSINESS PROFILE ---\n"
            f"Name: {context['business_name']}\n"
            f"Category: {context['business_category']}\n"
            f"Type: {context['business_type']}\n"
            f"Location: {context['location']}\n"
            f"Main Services: {context['services']}\n"
            f"Target Customers: {context['target_customer_type']}\n\n"
            "--- DETAILED CONTEXT ---\n"
            f"Problem Statement: {context['client_problem_statement']}\n"
            f"Process Description: {context['client_process_description']}\n"
            f"Service/Product Details: {context['service_or_product']}\n"
            f"Expertise Domain: {context['expertise_domain']}\n"
            f"General Knowledge Context: {context['domain_context']}\n\n"
            f"QUESTIONS TO EVALUATE: {json.dumps(questions)}\n\n"
            "TASK:\n"
            "Score how completely the provided context answers each question.\n"
            "If the context provides specific, actionable details for a question, the score should be high.\n"
            'Return a JSON object with key "coverage_score" (float 0.0–1.0) '
            'and key "reasoning" (short string explaining the gaps or strengths).'
        )
        result = self._call_llm(system, user)
        score = float(result.get("coverage_score", 0.0))
        logger.debug("Coverage score: %.4f | reasoning: %s", score, result.get("reasoning"))
        return round(min(max(score, 0.0), 1.0), 4)

    def run(self, context: ScoringContext) -> dict[str, Any]:
        """
        Execute the full criterion (generate → score) and return a result dict.

        Returns:
            ``{"score": float, "questions": list[str]}``
        """
        questions = self.generate_questions(context)
        score = self.score_coverage(context, questions)
        return {"score": score, "questions": questions}
