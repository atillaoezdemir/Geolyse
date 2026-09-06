from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select

from infra.db.session import get_session
from packages.core.db.models.CopilotConversation import CopilotConversation


def purge_expired_copilot_conversations() -> int:
    """Delete expired conversations and their cascade-owned Copilot records."""
    with get_session() as session:
        rows = session.scalars(
            select(CopilotConversation).where(CopilotConversation.expires_at <= datetime.now(timezone.utc))
        ).all()
        for row in rows:
            session.delete(row)
        return len(rows)
