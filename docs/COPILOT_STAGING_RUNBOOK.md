# Copilot Staging Runbook

This runbook prepares the Copilot backend for staging. It intentionally does not
enable Copilot or run migrations against a shared environment automatically.

## 1. Configure staging

Set these variables in the staging API service. Keep `COPILOT_ENABLED=false`
until the migration and smoke tests have completed.

```dotenv
COPILOT_ENABLED=false
COPILOT_RETENTION_DAYS=30
COPILOT_MAX_MESSAGE_CHARS=4000
COPILOT_MAX_CONTEXT_TOKENS=8000
COPILOT_MAX_OUTPUT_TOKENS=800
COPILOT_ACTION_TTL_SECONDS=600
COPILOT_MAX_CONCURRENT_REQUESTS=2
GEMINI_API_KEY=<staging-secret>
GEMINI_MODEL=gemini-3.1-flash-lite
```

Set the existing `GEMINI_INPUT_USD_PER_MILLION_TOKENS` and
`GEMINI_OUTPUT_USD_PER_MILLION_TOKENS` values so persisted cost estimates are
meaningful. Never put the Gemini key in a tracked file.

## 2. Apply the database migration

Check the migration chain first:

```bash
poetry run alembic heads
```

The expected head is `b1c2d3e4f5a6`. On the intended staging database only:

```bash
poetry run alembic upgrade head
poetry run alembic check
```

Verify that `copilot_conversations`, `copilot_messages`, and
`copilot_pending_actions` exist and that deleting a conversation cascades to
the two dependent tables.

## 3. Deploy retention

Publish the `copilot-retention` deployment from `prefect.yaml`. It is scheduled
daily at 03:00 UTC and removes conversations past `expires_at`, including their
messages and pending actions.

Confirm the deployment is visible in Prefect, then trigger one manual test run
against an expired staging conversation. It must remove only expired records.

## 4. Smoke-test the API safely

Set `COPILOT_ENABLED=true` only after steps 1–3 pass. Use a disposable staging
admin and project.

1. Create a global conversation and ask a product-help question.
2. Create a project-scoped conversation and ask about score, page, PDF, report,
   recommendation, and pipeline information.
3. Confirm that source IDs and navigation cards refer only to that project.
4. With Gemini unavailable, confirm the response falls back to the Markdown
   article without exposing provider errors.
5. Test a model timeout or rate-limit response and confirm the same fallback.
6. Offer an action, cancel it, and verify no mutation ran.
7. Offer a second action, confirm it once, then verify a second confirmation is
   rejected.
8. Verify the action token expires after ten minutes.

Use an isolated test project for mutation checks. Do not test archive, rerun, or
cancel actions against customer projects.

## 5. Release gate

Before production enablement, verify:

- focused Copilot tests and `poetry run ruff check .` pass;
- token and estimated USD cost are persisted for successful Gemini responses;
- application logs contain neither Gemini keys nor raw HTML/PDF/provider bodies;
- the retention deployment succeeds at least once;
- frontend uses a fresh conversation when the selected project changes.

Production rollout starts with `COPILOT_ENABLED=false` by default and is enabled
only after the release owner has completed this checklist.
