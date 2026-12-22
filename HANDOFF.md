# Handoff

Snapshot: 2026-12-22, after the `User` table and user detail schema. Verify with `git log` and `git status` before relying on it. Read [AGENTS.md](AGENTS.md) first.

## Done

- Setup, `/health`, `Event` model, Pydantic schemas, test fixtures.
- All `crud.py` event functions.
- All Phase 1 event endpoints: add, list, search, update, delete (no login yet).
- Start of authentication: the `User` table and the `UserBase` schema (username and email checks). No register or login endpoint, password hashing or JWT yet.

## Latest session

| File | Change |
|---|---|
| `app/models.py` | New `User` table: case-insensitive unique `username` and `email`, `role` (`admin` or `user`, default `user`), `hashed_password`, `registered_at` (UTC) |
| `app/schemas.py` | New `UserBase` (`username`, `email`): username 3 to 30 letters, numbers or underscores; email checked and saved in lower case; `role` is rejected |
| `requirements.txt` | Adds `email-validator` (needed by Pydantic's `EmailStr`) |
| `tests/test_users.py`, `tests/test_user_schemas.py` | New: table and schema tests |
| `tests/test_startup.py` | Now expects the `events` and `users` tables |

Commits: `4fef829` (red) then `02c7944` (green).

## Tests

**155 pass** (schemas 51, endpoints 51, crud 17, model 10, health 1, startup 1, user table 11, user schemas 13).

## Known bugs and gaps

- Schemas are lax: `"5"` and `true` are accepted as seat counts. Booking tickets must be strict whole numbers.
- Unknown search parameters are silently ignored (not specified in `plan.md`).
- `README.md` is empty; there is no `prompts/`.
- Commits without a proper AI trailer: `b69e824` (malformed), `e5c8209` (none). Ask the user before rewriting anything; both are already pushed.
- All commits up to `fb2d978` were pushed to `origin/main` on 2026-12-22, including `b69e824` and `e5c8209`. Fixing their trailers would now need a force-push.

## Next steps

1. **Continue authentication:** password hashing, `UserCreate` (password rule) and `UserResponse` schemas, `crud` user functions, `POST /api/auth/register` and `/login`, JWT, then protect the event endpoints (admin-only for add, update and delete). Existing API tests will then need tokens.
2. **Design bookings** with safe seat counting.
3. Start `README.md` and `prompts/`.

## Context

- A model change needs `events.db` deleted if it already has tables; there is no migration tool. An existing `events.db` has no `users` table until the app restarts (`create_all` adds missing tables, but does not change existing ones).
- `role` is not part of any request schema, so an admin can only be made by hand in the database or by a later admin step. How the first admin is created is not decided.
- Usernames and emails compare ignoring case in the database (`NOCASE`). The schema lower-cases email only; usernames keep their case.
- `UserBase` is only the part a client may send. The password field will go in a separate schema.
- Start `prompts/` early: the assessment needs the raw export of **every** session, including earlier ones.
- Limits: price 99,999,999.99 (column size), seats 1,000,000 (project choice). `EventResponse` shares them, so adding seats or cancelling must not push an event over the seat limit.
- Search hiding past events was a project choice, not an assessment rule.
- When splitting a commit, `git add` new files explicitly. An untracked test file was once left out of a "red" commit.
