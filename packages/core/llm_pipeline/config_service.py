from __future__ import annotations

from datetime import datetime
from uuid import NAMESPACE_URL, uuid5

from sqlalchemy import select
from sqlalchemy.orm import Session

from packages.core.db.models.LLMContentType import LLMContentType
from packages.core.db.models.LLMContentTypeCriterion import LLMContentTypeCriterion
from packages.core.db.models.LLMCriterion import LLMCriterion
from packages.core.db.models.LLMCriterionStep import LLMCriterionStep
from packages.core.llm_pipeline.defaults import (
    CONTENT_TYPE_CRITERIA,
    CONTENT_TYPES,
    CRITERIA,
    STEPS,
    SUPERSEDED_PROMPTS,
)


def ensure_default_llm_config(session: Session) -> None:
    now = datetime.now()
    content_types: dict[str, LLMContentType | None] = {
        seed.code: _get_content_type(session, seed.code) for seed in CONTENT_TYPES
    }
    criteria: dict[str, LLMCriterion | None] = {
        seed.code: _get_criterion(session, seed.code) for seed in CRITERIA
    }

    for content_type_seed in CONTENT_TYPES:
        content_type_row = content_types[content_type_seed.code]
        if content_type_row is None:
            content_type_row = LLMContentType(
                id=_seed_id("content_type", content_type_seed.code),
                code=content_type_seed.code,
                name=content_type_seed.name,
                description=content_type_seed.description,
                sort_order=content_type_seed.sort_order,
                is_active=True,
            )
            session.add(content_type_row)
            content_types[content_type_seed.code] = content_type_row
        else:
            content_type_row.name = content_type_seed.name
            content_type_row.description = content_type_seed.description
            content_type_row.sort_order = content_type_seed.sort_order
            content_type_row.updated_at = now

    for criterion_seed in CRITERIA:
        criterion_row = criteria[criterion_seed.code]
        if criterion_row is None:
            criterion_row = LLMCriterion(
                id=_seed_id("criterion", criterion_seed.code),
                code=criterion_seed.code,
                name=criterion_seed.name,
                description=criterion_seed.description,
                sort_order=criterion_seed.sort_order,
                weight=None,
                is_active=True,
            )
            session.add(criterion_row)
            criteria[criterion_seed.code] = criterion_row
        else:
            criterion_row.name = criterion_seed.name
            criterion_row.description = criterion_seed.description
            criterion_row.sort_order = criterion_seed.sort_order
            criterion_row.weight = None
            criterion_row.updated_at = now

    session.flush()

    for step_seed in STEPS:
        step_row = _get_step(session, step_seed.code)
        criterion_id = None
        if step_seed.criterion_code:
            criterion = criteria[step_seed.criterion_code]
            assert criterion is not None
            criterion_id = criterion.id
        if step_row is None:
            session.add(
                LLMCriterionStep(
                    id=_seed_id("step", step_seed.code),
                    criterion_id=criterion_id,
                    code=step_seed.code,
                    name=step_seed.name,
                    description=step_seed.description,
                    prompt_template=step_seed.prompt_template,
                    input_keys=step_seed.input_keys,
                    parser_code=step_seed.parser_code,
                    depends_on_step_code=step_seed.depends_on_step_code,
                    sort_order=step_seed.sort_order,
                    is_active=True,
                )
            )
        else:
            step_row.criterion_id = criterion_id
            step_row.name = step_seed.name
            step_row.description = step_seed.description
            step_row.input_keys = step_seed.input_keys
            step_row.parser_code = step_seed.parser_code
            step_row.depends_on_step_code = step_seed.depends_on_step_code
            step_row.sort_order = step_seed.sort_order
            if _is_shipped_prompt(step_seed.code, step_row.prompt_template):
                step_row.prompt_template = step_seed.prompt_template
            step_row.updated_at = now

    session.flush()

    for content_type_code, criterion_codes in CONTENT_TYPE_CRITERIA.items():
        content_type = content_types[content_type_code]
        assert content_type is not None
        for index, criterion_code in enumerate(criterion_codes):
            criterion = criteria[criterion_code]
            assert criterion is not None
            mapping = session.scalar(
                select(LLMContentTypeCriterion)
                .where(LLMContentTypeCriterion.content_type_id == content_type.id)
                .where(LLMContentTypeCriterion.criterion_id == criterion.id)
                .limit(1)
            )
            if mapping is None:
                session.add(
                    LLMContentTypeCriterion(
                        id=_seed_id("mapping", f"{content_type_code}:{criterion_code}"),
                        content_type_id=content_type.id,
                        criterion_id=criterion.id,
                        sort_order=index * 10,
                        is_enabled=True,
                    )
                )
            else:
                mapping.sort_order = index * 10
                mapping.updated_at = now


def _is_shipped_prompt(step_code: str, stored_prompt: str) -> bool:
    """Whether the stored prompt is one this repository shipped rather than an admin edit.

    Prompt edits made through the AI pipeline screen must survive seeding, so only prompts
    that match the current default or a superseded one are refreshed from `STEPS`.
    """
    for step_seed in STEPS:
        if step_seed.code != step_code:
            continue
        if stored_prompt == step_seed.prompt_template:
            return True
        break
    return stored_prompt in SUPERSEDED_PROMPTS.get(step_code, ())


def _get_content_type(session: Session, code: str) -> LLMContentType | None:
    return session.scalar(select(LLMContentType).where(LLMContentType.code == code).limit(1))


def _get_criterion(session: Session, code: str) -> LLMCriterion | None:
    return session.scalar(select(LLMCriterion).where(LLMCriterion.code == code).limit(1))


def _get_step(session: Session, code: str) -> LLMCriterionStep | None:
    return session.scalar(select(LLMCriterionStep).where(LLMCriterionStep.code == code).limit(1))


def _seed_id(kind: str, code: str):
    return uuid5(NAMESPACE_URL, f"geolyse:llm:{kind}:{code}")
