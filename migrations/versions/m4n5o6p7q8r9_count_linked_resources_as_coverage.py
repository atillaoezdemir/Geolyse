"""count linked resources as coverage in scoreCoverage

Revision ID: m4n5o6p7q8r9
Revises: l3m4n5o6p7q8
Create Date: 2026-08-26 00:00:00.000000
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op


revision: str = "m4n5o6p7q8r9"
down_revision: Union[str, Sequence[str], None] = "l3m4n5o6p7q8"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# This revision is already applied to deployed databases, so it must stay in the history.
# `ensure_default_llm_config` now performs the same refresh at runtime through
# `SUPERSEDED_PROMPTS`; both paths only replace a prompt that still holds the previous
# default, so admin-edited prompts survive either way.
PREVIOUS_PROMPT = """You are evaluating content for GEO (Generative Engine Optimization) — how well content is likely to be retrieved and cited by AI search engines like ChatGPT or Perplexity.
Your task: evaluate how directly and completely the content below answers each question in the list.
User questions: {{generated_questions}}
Content to evaluate:
\"\"\"
{{content}}
\"\"\"
For each question, respond with exactly this format:
QUESTION [number]: [the question]
COVERAGE: [Full / Partial / None]
REASONING: [One sentence. If Full or Partial: quote the specific part of the content that answers it. If None: state what is missing.]
SCORE: [Full = 2, Partial = 1, None = 0]
After all questions, add:
TOTAL SCORE: [sum] / 14
STRONGEST AREA: [one sentence — which question(s) does the content cover most directly]
CRITICAL GAP: [one sentence — the single most important question left unanswered, or "None" if fully covered]
RECOMMENDATION: [one sentence — what to add to improve coverage]
Do not add any text outside the specified fields."""


CURRENT_PROMPT = """You are evaluating content for GEO (Generative Engine Optimization) — how well content is likely to be retrieved and cited by AI search engines like ChatGPT or Perplexity.
Your task: evaluate how completely the content below answers each question in the list.
User questions: {{generated_questions}}
Content to evaluate:
\"\"\"
{{content}}
\"\"\"
Linked resources count as coverage. A page is allowed to answer a question by sending the reader to a dedicated destination instead of repeating it inline. Never assume the destination is empty or insufficient, and never deduct points because the answer lives one click away.
Use these coverage levels:
* Full — the content answers the question itself, inline.
* Referred — the content does not answer the question inline, but explicitly points the reader to a specific destination (a named link, page, document, form, downloadable file, office, or contact) whose stated purpose covers that question. Referred is worth as much as Full.
* Partial — the content answers the question only in part, and neither the rest of the content nor an explicit reference covers the remainder.
* None — the content neither answers the question nor points anywhere that would.
A reference only qualifies as Referred when the text makes the destination and its purpose identifiable. A bare unlabeled URL, a generic navigation entry, or a catch-all "contact us" line is not a reference — judge those questions on the inline content alone.
For each question, respond with exactly this format:
QUESTION [number]: [the question]
COVERAGE: [Full / Referred / Partial / None]
REASONING: [One sentence. If Full or Partial: quote the specific part of the content that answers it. If Referred: quote the reference and name the destination it points to. If None: state what is missing.]
SCORE: [Full = 2, Referred = 2, Partial = 1, None = 0]
After all questions, add:
TOTAL SCORE: [sum] / 14
REFERRED COUNT: [number of questions scored as Referred]
STRONGEST AREA: [one sentence — which question(s) does the content cover most directly]
CRITICAL GAP: [one sentence — the single most important question that is neither answered nor referred, or "None" if everything is covered]
RECOMMENDATION: [one sentence — what to add to improve coverage; do not recommend duplicating content that is already reachable through an explicit reference]
Do not add any text outside the specified fields."""


def _replace_prompt(previous: str, current: str) -> None:
    op.execute(
        sa.text(
            "UPDATE llm_criterion_steps SET prompt_template = :current, updated_at = now() "
            "WHERE code = 'scoreCoverage' AND prompt_template = :previous"
        ).bindparams(current=current, previous=previous)
    )


def upgrade() -> None:
    _replace_prompt(previous=PREVIOUS_PROMPT, current=CURRENT_PROMPT)


def downgrade() -> None:
    _replace_prompt(previous=CURRENT_PROMPT, current=PREVIOUS_PROMPT)
