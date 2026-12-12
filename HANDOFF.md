# Handoff

Snapshot: 2026-12-12, `main` at `0991a70` plus the `POST`, list and search commit. Verify with `git log` and `git status` before relying on it. Read [AGENTS.md](AGENTS.md) first.

## Done

- Setup, `/health`, `Event` model, Pydantic schemas, test fixtures.
- All `crud.py` event functions.
- `POST /api/events`, `GET /api/events`, `GET /api/events/search`.

## Latest session

| File | Change |
|---|---|
| `app/crud.py` | New: create, get, list upcoming, update, delete; `_save` helper (refactor) |
| `tests/test_crud.py` | Red tests for those functions |
| `tests/test_events_api.py` | New: red tests for `POST`, list and search |
| `app/routers/events.py` | New: add, list and search routes |
| `app/schemas.py` | `EventSearch` query schema |
| `app/crud.py` | `search_events`; shared `_upcoming_query` |
| `app/main.py` | Includes the event router |
| `plan.md` | Search moved into Phase 1, with parameters and errors |
| `AGENTS.md`, `PROJECT_SUMMARY.md`, `HANDOFF.md` | New documentation |

## Tests

**103 pass** (endpoints 32, schemas 45, crud 17, model 8, health 1).

## Known bugs and gaps

- No `PUT` or `DELETE` routes, and no API tests for them.
- No test covers startup table creation (checked by hand: it works).
- `event_code` uniqueness is case-sensitive in the database, unlike `plan.md`.
- `date_time` has no index, unlike `plan.md`.
- No upper bound on price or seats: `available_seats=2**70` passes the schema, raises `OverflowError` on save, and `POST` returns `500`.
- Schemas are lax: `"5"` and `true` are accepted as seat counts. Booking tickets must be strict whole numbers.
- Unknown search parameters are silently ignored (not specified in `plan.md`).
- `README.md` is empty; there is no `prompts/`.
- Commits without a proper AI trailer: `b69e824` (malformed), `e5c8209` (none). Ask the user before rewriting anything; `b69e824` is already pushed.
- **No commit after `b69e824` is pushed** to `origin/main` (as of the last fetch).

## Next steps

1. **Red then green for `PUT` and `DELETE`** (`200`, `204`, `404`, `409`, `422`).
2. **Close gaps test-first:** upper bounds on price and seats, case-insensitive unique code, `date_time` index, startup table test (`client` skips the lifespan).
3. **Design authentication** before bookings; existing API tests will then need tokens.
4. Start `README.md` and `prompts/`.

## Context

- Start `prompts/` early: the assessment needs the raw export of **every** session, including earlier ones.
- Search hiding past events was a project choice, not an assessment rule.
- When splitting a commit, `git add` new files explicitly. An untracked test file was once left out of a "red" commit.
