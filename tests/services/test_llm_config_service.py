from __future__ import annotations

from sqlalchemy import select

import packages.core.db.models  # noqa: F401
from packages.core.db.models.LLMCriterionStep import LLMCriterionStep
from packages.core.llm_pipeline.config_service import ensure_default_llm_config
from packages.core.llm_pipeline.defaults import STEPS, SUPERSEDED_PROMPTS


def _get_step(db_session, code: str) -> LLMCriterionStep:
    step = db_session.scalar(select(LLMCriterionStep).where(LLMCriterionStep.code == code))
    assert step is not None
    return step


def _default_prompt(code: str) -> str:
    return next(step.prompt_template for step in STEPS if step.code == code)


def test_seeding_refreshes_a_superseded_prompt(db_session) -> None:
    ensure_default_llm_config(db_session)
    step = _get_step(db_session, "scoreCoverage")
    step.prompt_template = SUPERSEDED_PROMPTS["scoreCoverage"][0]
    db_session.flush()

    ensure_default_llm_config(db_session)

    assert _get_step(db_session, "scoreCoverage").prompt_template == _default_prompt(
        "scoreCoverage"
    )


def test_seeding_keeps_an_admin_edited_prompt(db_session) -> None:
    ensure_default_llm_config(db_session)
    step = _get_step(db_session, "scoreCoverage")
    step.prompt_template = "Custom prompt written by an admin."
    db_session.flush()

    ensure_default_llm_config(db_session)

    assert (
        _get_step(db_session, "scoreCoverage").prompt_template
        == "Custom prompt written by an admin."
    )


def test_superseded_prompts_are_not_current_defaults() -> None:
    for code, previous_prompts in SUPERSEDED_PROMPTS.items():
        current = _default_prompt(code)
        assert current not in previous_prompts
