"""
Shared foundation for the LLM scoring pipeline.

Provides:
- Model / endpoint configuration constants.
- ``ScoringContext`` – the canonical typed dict passed into every criterion.
- ``BaseCriterion`` – base class with the ``_call_llm`` helper.
"""

import json
import logging
from typing import Any

from openai import OpenAI
from typing import TypedDict

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Model & endpoint configuration
# ---------------------------------------------------------------------------
LOCAL_BASE_URL = "http://127.0.0.1:1234/v1"
MODEL_NAME = "qwen/qwen3-14b"


# ---------------------------------------------------------------------------
# Canonical context shape shared across all criteria
# ---------------------------------------------------------------------------
class ScoringContext(TypedDict):
    business_name: str
    business_category: str
    services: str
    target_customer_type: str
    location: str
    client_problem_statement: str
    client_process_description: str
    business_type: str
    service_or_product: str
    domain_context: str
    core_relationship: str
    expertise_domain: str


# ---------------------------------------------------------------------------
# Base class
# ---------------------------------------------------------------------------
class BaseCriterion:
    """
    Abstract base for all scoring criteria.

    Subclasses only need to implement their scoring logic; the LLM wiring
    is provided here.
    """

    def __init__(self, client: OpenAI, model_name: str = MODEL_NAME) -> None:
        self.client = client
        self.model_name = model_name

    def _call_llm(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        """
        Execute a single LLM call and return a parsed JSON dict.

        JSON output is enforced via prompt instructions (LM Studio does not
        support ``response_format: json_object``).

        Returns an empty dict on parse failure (error is logged).
        """
        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
        )
        raw = response.choices[0].message.content or "{}"
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            logger.error("LLM returned non-JSON content: %s", raw)
            return {}
