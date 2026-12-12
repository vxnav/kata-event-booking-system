# Handoff

Snapshot: 2026-12-12, after the `PUT` and `DELETE` green commit. Verify with `git log` and `git status` before relying on it. Read [AGENTS.md](AGENTS.md) first.

## Done

- Setup, `/health`, `Event` model, Pydantic schemas, test fixtures.
- All `crud.py` event functions.
- All Phase 1 event endpoints: add, list, search, update, delete (no login yet).

## Latest session

| File | Change |
|---|---|
| `app/crud.py` | Event create, read, search, update, delete |
| `app/routers/events.py` | New: the five event routes |
| `app/schemas.py` | `EventSearch` query schema |
| `app/main.py` | Includes the event router |
| `tests/test_crud.py`, `tests/test_events_api.py` | CRUD and endpoint tests, written red first |
| `plan.md` | Search moved into Phase 1 |
| `AGENTS.md`, `PROJECT_SUMMARY.md`, `HANDOFF.md` | New documentation |

## Tests

**116 pass** (schemas 45, endpoints 45, crud 17, model 8, health 1).

## Known bugs and gaps

- Very large numbers cause `500`: seats in `POST`/`PUT`, or the ID in `/api/events/{id}` (`OverflowError`). Price has no upper bound either.
- `event_code` uniqueness is case-sensitive in the database, unlike `plan.md`.
- `date_time` has no index, unlike `plan.md`.
- No test covers startup table creation (checked by hand: it works).
- Schemas are lax: `"5"` and `true` are accepted as seat counts. Booking tickets must be strict whole numbers.
- Unknown search parameters are silently ignored (not specified in `plan.md`).
- `README.md` is empty; there is no `prompts/`.
- Commits without a proper AI trailer: `b69e824` (malformed), `e5c8209` (none). Ask the user before rewriting anything; `b69e824` is already pushed.
- **No commit after `b69e824` is pushed** to `origin/main` (as of the last fetch).

## Next steps

1. **Close gaps test-first:** upper bounds on numbers, case-insensitive unique code, `date_time` index, startup table test (`client` skips the lifespan).
2. **Design authentication** (users, register, login, JWT, admin role); existing API tests will then need tokens.
3. **Design bookings** with safe seat counting.
4. Start `README.md` and `prompts/`.

## Context

- Start `prompts/` early: the assessment needs the raw export of **every** session, including earlier ones.
- Search hiding past events was a project choice, not an assessment rule.
- When splitting a commit, `git add` new files explicitly. An untracked test file was once left out of a "red" commit.
