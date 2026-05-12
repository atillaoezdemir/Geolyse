"""
LLM Scoring Pipeline – Orchestrator

Runs all six scoring criteria sequentially and aggregates the results.
Each criterion lives in its own module under ``criteria/``.

Criteria (in order):
  1. DIRECT INFORMATION COVERAGE  – criteria/direct_information_coverage.py
  2. UNIQUE REFERENCE CONTEXT     – criteria/unique_reference_context.py
  3. LOGICAL CORRECTNESS          – criteria/logical_correctness.py
  4. CONTEXTUAL INTEGRITY         – criteria/contextual_integrity.py
  5. AUTHORITY SIGNAL             – criteria/authority_signal.py
  6. CITATION CAPABILITY          – criteria/citation_capability.py

Useful Resources:
- OpenAI Python API: https://github.com/openai/openai-python
- Prompt Engineering Guide: https://platform.openai.com/docs/guides/prompt-engineering
"""

import logging
from typing import Any

from openai import OpenAI

from services.pipeline.src.flows.llm_scoring._base import (
    LOCAL_BASE_URL,
    MODEL_NAME,
    ScoringContext,
)
from services.pipeline.src.flows.llm_scoring.criteria.authority_signal import AuthoritySignal
from services.pipeline.src.flows.llm_scoring.criteria.citation_capability import CitationCapability
from services.pipeline.src.flows.llm_scoring.criteria.contextual_integrity import ContextualIntegrity
from services.pipeline.src.flows.llm_scoring.criteria.direct_information_coverage import (
    DirectInformationCoverage,
)
from services.pipeline.src.flows.llm_scoring.criteria.logical_correctness import LogicalCorrectness
from services.pipeline.src.flows.llm_scoring.criteria.unique_reference_context import (
    UniqueReferenceContext,
)

logger = logging.getLogger(__name__)


class LLMCustomerScorer:
    """
    Orchestrates all six LLM scoring criteria sequentially.

    Each criterion is instantiated with the shared OpenAI client so that the
    connection is reused across all calls within a single scoring run.
    """

    def __init__(
        self,
        model_name: str = MODEL_NAME,
        base_url: str = LOCAL_BASE_URL,
        api_key: str = "not-needed",
    ) -> None:
        """
        Args:
            model_name: Model identifier (default: qwen/qwen3-14b).
            base_url:   OpenAI-compatible endpoint (default: local LM Studio).
            api_key:    Ignored by local servers; required by the SDK.
        """
        client = OpenAI(base_url=base_url, api_key=api_key)

        self._criteria = {
            "coverage": DirectInformationCoverage(client, model_name),
            "uniqueness": UniqueReferenceContext(client, model_name),
            "logical_correctness": LogicalCorrectness(client, model_name),
            "relationship_depth": ContextualIntegrity(client, model_name),
            "authority_signals": AuthoritySignal(client, model_name),
            "citability": CitationCapability(client, model_name),
        }

    # -----------------------------------------------------------------------
    # Pre-computation helpers
    # -----------------------------------------------------------------------

    @staticmethod
    def _build_context(customer_data: dict[str, Any]) -> ScoringContext:
        """
        Normalise raw customer data into the canonical ScoringContext shape.

        Supports both the legacy field names (primary_service / secondary_service)
        and the new expanded business-profile fields.
        """
        services = customer_data.get("services") or customer_data.get("primary_service", "")
        target_customer_type = (
            customer_data.get("target_customer_type")
            or customer_data.get("secondary_service", "")
        )

        # domain_context: prefer explicit field, fall back to composite
        domain_context = customer_data.get("domain_context", "") or " | ".join(
            p
            for p in [
                customer_data.get("business_category", ""),
                services,
                customer_data.get("description", ""),
            ]
            if p
        )

        # core_relationship: prefer explicit field, fall back to target_audience
        core_relationship = (
            customer_data.get("core_relationship", "")
            or customer_data.get("target_audience", "general public")
        )

        # expertise_domain: prefer explicit field, fall back to composite
        expertise_domain = customer_data.get("expertise_domain", "") or (
            f"{services} for {target_customer_type}" if target_customer_type else services
        )

        return ScoringContext(
            business_name=customer_data.get("business_name", ""),
            business_category=customer_data.get("business_category", ""),
            services=services,
            target_customer_type=target_customer_type,
            location=customer_data.get("location", ""),
            client_problem_statement=customer_data.get("client_problem_statement", ""),
            client_process_description=customer_data.get("client_process_description", ""),
            business_type=customer_data.get("business_type", ""),
            service_or_product=customer_data.get("service_or_product", ""),
            domain_context=domain_context,
            core_relationship=core_relationship,
            expertise_domain=expertise_domain,
        )

    # -----------------------------------------------------------------------
    # Main entry point
    # -----------------------------------------------------------------------

    def process_and_score(self, customer_data: dict[str, Any]) -> dict[str, Any]:
        """
        Score customer data against all six criteria sequentially.

        Args:
            customer_data: Raw business profile dict.

        Returns:
            Dict with per-criterion scores and an ``overall_score`` (average).
        """
        context = self._build_context(customer_data)
        scoring_results: dict[str, Any] = {}

        criterion_labels = [
            ("coverage",            "DIRECT INFORMATION COVERAGE"),
            ("uniqueness",          "UNIQUE REFERENCE CONTEXT"),
            ("logical_correctness", "LOGICAL CORRECTNESS"),
            ("relationship_depth",  "CONTEXTUAL INTEGRITY"),
            ("authority_signals",   "AUTHORITY SIGNAL"),
            ("citability",          "CITATION CAPABILITY"),
        ]

        for i, (key, label) in enumerate(criterion_labels, 1):
            logger.info("Scoring criterion %d/6: %s", i, label)
            result = self._criteria[key].run(context)
            scoring_results[key] = result["score"]

        # Overall score – simple average of the six numeric scores
        scores = list(scoring_results.values())
        scoring_results["overall_score"] = round(sum(scores) / len(scores), 4) if scores else 0.0

        return scoring_results