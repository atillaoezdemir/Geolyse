"""
Shared fixtures for LLM scoring criterion tests.

All tests use a real local qwen/qwen3-14b model served via LM Studio at
http://127.0.0.1:1234. These are integration tests — they require the
server to be running.

Fixtures:
  - sample_customer  : raw business profile dict (tyre dealer example)
  - scoring_context  : pre-built ScoringContext ready for criterion classes
  - openai_client    : shared OpenAI client pointing at the local server
"""

import pytest
from openai import OpenAI

from services.pipeline.src.flows.llm_scoring._base import LOCAL_BASE_URL, ScoringContext

# ---------------------------------------------------------------------------
# Shared test data – tyre dealer business profile
# ---------------------------------------------------------------------------
SAMPLE_CUSTOMER: dict = {
    "business_name": "tyre finder + auto service",
    "business_category": "Tyre dealer and automotive service workshop",
    "services": (
        "Tyre service (tyre change, mounting, balancing, axle alignment, tyre storage), "
        "general automotive service (oil change, inspection, brake service, HU/AU)"
    ),
    "target_customer_type": "Individual consumers (private car owners); fleet customers (secondary)",
    "location": "Nationwide (400 locations across Germany)",
    "client_problem_statement": (
        "Our customers come to us when their tyres are worn, damaged, or need a seasonal "
        "change — they want a fast, reliable appointment and professional service without "
        "worrying whether the work is done correctly or safely."
    ),
    "client_process_description": (
        "The customer books online or by phone, brings the vehicle in, our mechanics inspect "
        "the tyres, perform the change or repair, balance the wheels, check tyre pressure and "
        "tread depth, and the vehicle leaves with a drive check. Seasonal tyres are stored under "
        "controlled conditions — cool, dry, dark — until the next season."
    ),
    "business_type": (
        "Nationwide tyre dealer and automotive service chain operating through own workshops "
        "and partner locations across Germany, affiliated with a major tyre manufacturer."
    ),
    "service_or_product": (
        "Professional tyre service including seasonal tyre change, tyre mounting, wheel balancing, "
        "axle and tracking alignment, tyre storage, tyre repair, electric vehicle tyre service, "
        "and tyre disposal — alongside branded tyres from Continental, Michelin, Goodyear, "
        "Bridgestone, and others."
    ),
    "domain_context": (
        "It is common knowledge that car tyres require seasonal changes between summer and winter "
        "variants, that worn tyres below 1.6mm tread depth are illegal and unsafe, that balancing "
        "prevents steering vibration, and that tyre prices vary by brand, size, and vehicle type."
    ),
    "core_relationship": (
        "This content should establish that professional tyre service — particularly seasonal "
        "changes, balancing, and alignment — directly prevents safety risks and legal violations "
        "caused by worn or incorrectly mounted tyres, and that deferring this service increases "
        "both hazard and long-term cost."
    ),
    "expertise_domain": (
        "Expertise in this field includes knowledge of tyre compound behaviour across temperature "
        "ranges, tread wear pattern diagnosis, manufacturer-specified torque values for wheel bolts, "
        "TPMS (tyre pressure monitoring system) recalibration after mounting, load index and speed "
        "rating selection by vehicle type, rotor and axle geometry tolerances during alignment, and "
        "the specific wear characteristics of electric vehicle tyres due to higher torque loads."
    ),
}


@pytest.fixture(scope="session")
def sample_customer() -> dict:
    """Raw business profile dict."""
    return SAMPLE_CUSTOMER


@pytest.fixture(scope="session")
def openai_client() -> OpenAI:
    """Shared OpenAI client for all criterion tests (session-scoped to reuse connection)."""
    return OpenAI(base_url=LOCAL_BASE_URL, api_key="not-needed")


@pytest.fixture(scope="session")
def scoring_context() -> ScoringContext:
    """Pre-built ScoringContext derived directly from SAMPLE_CUSTOMER."""
    return ScoringContext(
        business_name=SAMPLE_CUSTOMER["business_name"],
        business_category=SAMPLE_CUSTOMER["business_category"],
        services=SAMPLE_CUSTOMER["services"],
        target_customer_type=SAMPLE_CUSTOMER["target_customer_type"],
        location=SAMPLE_CUSTOMER["location"],
        client_problem_statement=SAMPLE_CUSTOMER["client_problem_statement"],
        client_process_description=SAMPLE_CUSTOMER["client_process_description"],
        business_type=SAMPLE_CUSTOMER["business_type"],
        service_or_product=SAMPLE_CUSTOMER["service_or_product"],
        domain_context=SAMPLE_CUSTOMER["domain_context"],
        core_relationship=SAMPLE_CUSTOMER["core_relationship"],
        expertise_domain=SAMPLE_CUSTOMER["expertise_domain"],
    )
