# Copilot Instructions

Follow the repository guidance in `AGENTS.md`.

Key reminders:

- Python is 3.12, Pydantic is v1, Prefect is v2, SQLAlchemy is v2 style.
- Keep API routers thin and place persistence in repositories.
- Add Alembic migrations for DB model changes.
- Use `poetry run pytest`, `poetry run ruff check .`, and `poetry run mypy .` for verification.
- Never add secrets or live API keys to tracked files.
