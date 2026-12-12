# Handoff

Snapshot: 2026-12-12, `main` at `fffa5e0`. Verify with `git log` and `git status` before relying on it. Read [AGENTS.md](AGENTS.md) first.

## Done

- Setup, `/health`, `Event` model, Pydantic schemas, test fixtures.
- All `crud.py` event functions except search.

## Latest session

| File | Change |
|---|---|
| `app/crud.py` | New: create, get, list upcoming, update, delete; `_save` helper (refactor) |
| `tests/test_crud.py` | Red tests for those functions |
| `tests/test_events_api.py` | New: red tests for `POST`, list and search |
| `plan.md` | Search moved into Phase 1, with parameters and errors |
| `AGENTS.md`, `PROJECT_SUMMARY.md`, `HANDOFF.md` | New documentation |

## Tests

103 collected: **71 pass, 17 fail, 15 error.** All 32 failures and errors are in `tests/test_events_api.py` and are the expected red state (routes return `404`; the errors are the search fixture failing for that reason).

Passing: crud 17, schemas 45, model 8, health 1.

## Known bugs and gaps

- **The running app creates no tables:** `app/main.py` never imports the models (`events.db` is empty). Tests hide this.
- No event routes; `app/routers/events.py` does not exist. `search_events` and `EventSearch` are not written.
- `event_code` uniqueness is case-sensitive in the database, unlike `plan.md`.
- `date_time` has no index, unlike `plan.md`.
- No upper bound on price or seats: `available_seats=2**70` passes the schema and raises `OverflowError` on save.
- Schemas are lax: `"5"` and `true` are accepted as seat counts. Booking tickets must be strict whole numbers.
- `README.md` is empty; there is no `prompts/`.
- Commits without a proper AI trailer: `b69e824` (malformed), `e5c8209` (none). Ask the user before rewriting anything; `b69e824` is already pushed.
- **No commit after `b69e824` is pushed** to `origin/main` (as of the last fetch).

## Next steps

1. **Green for `POST` and `GET /api/events`:** create `app/routers/events.py` and include it in `main.py` (`409` on `DuplicateEventCodeError`). This should also register the table at startup; add a test that proves it, since `client` skips the lifespan.
2. **Green for search:** `EventSearch` query schema (time-zone-aware dates, range checks), `crud.search_events`, route. For literal `%` and `_`, use `icontains(..., autoescape=True)`. SQLite ignores case for ASCII letters only.
3. **Red then green for `PUT` and `DELETE`** (`200`, `204`, `404`, `409`, `422`).
4. **Close model gaps test-first:** case-insensitive unique code, `date_time` index, upper bounds.
5. **Design authentication** before bookings; existing API tests will then need tokens.

## Context

- Start `prompts/` early: the assessment needs the raw export of **every** session, including earlier ones.
- Search hiding past events was a project choice, not an assessment rule.
- When splitting a commit, `git add` new files explicitly. An untracked test file was once left out of a "red" commit.
