# Handoff

Snapshot: 2026-12-12, after the Phase 1 gap fixes. Verify with `git log` and `git status` before relying on it. Read [AGENTS.md](AGENTS.md) first.

## Done

- Setup, `/health`, `Event` model, Pydantic schemas, test fixtures.
- All `crud.py` event functions.
- All Phase 1 event endpoints: add, list, search, update, delete (no login yet).

## Latest session

| File | Change |
|---|---|
| `app/crud.py` | Event create, read, search, update, delete |
| `app/routers/events.py` | New: the five event routes; ID range limit |
| `app/schemas.py` | `EventSearch` query schema; price and seat limits |
| `app/main.py` | Includes the event router; imports the models explicitly |
| `tests/` | CRUD, endpoint and limit tests written red first; startup test |
| `app/models.py` | Case-insensitive unique code; `date_time` index |
| `plan.md` | Search moved into Phase 1; number limits |
| `AGENTS.md`, `PROJECT_SUMMARY.md`, `HANDOFF.md` | New documentation |

## Tests

**131 pass** (schemas 51, endpoints 51, crud 17, model 10, health 1, startup 1).

## Known bugs and gaps

- Schemas are lax: `"5"` and `true` are accepted as seat counts. Booking tickets must be strict whole numbers.
- Unknown search parameters are silently ignored (not specified in `plan.md`).
- `README.md` is empty; there is no `prompts/`.
- Commits without a proper AI trailer: `b69e824` (malformed), `e5c8209` (none). Ask the user before rewriting anything; `b69e824` is already pushed.
- **No commit after `b69e824` is pushed** to `origin/main` (as of the last fetch).

## Next steps

1. **Design authentication** (users, register, login, JWT, admin role); existing API tests will then need tokens.
2. **Design bookings** with safe seat counting.
3. Start `README.md` and `prompts/`.

## Context

- A model change needs `events.db` deleted if it already has tables; there is no migration tool.
- Start `prompts/` early: the assessment needs the raw export of **every** session, including earlier ones.
- Limits: price 99,999,999.99 (column size), seats 1,000,000 (project choice). `EventResponse` shares them, so adding seats or cancelling must not push an event over the seat limit.
- Search hiding past events was a project choice, not an assessment rule.
- When splitting a commit, `git add` new files explicitly. An untracked test file was once left out of a "red" commit.
