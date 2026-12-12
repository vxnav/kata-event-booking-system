# AGENTS.md

How to work on this repository. These rules come from the user's instructions and from the Git history. Items marked **observed** were inferred from behaviour, not stated, so confirm before relying on them heavily.

## Start of a session

1. Read this file, then [HANDOFF.md](HANDOFF.md), then [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) and [plan.md](plan.md) as needed.
2. Verify the current state against the code, tests, `git status` and `git log`. Do not treat a feature as complete because a plan, a document or a commit message says so.
3. When asked to take over or assess the project: do not implement anything yet. Report concisely (completed work, current state, outstanding issues, next 3–5 prioritized steps) and do not modify files until the user approves.

## Working style

- Do only the step the user asked for. Work has gone one step at a time: red tests, then (on request) the green implementation, then (on request) a refactor.
- Commit only when the user asks. An unrequested commit was rejected once. The user often reviews and commits personally.
- If a choice is not settled by the assessment or `plan.md`, state what you chose so the user can change it before committing.
- **Observed:** the user adds their own explanatory comments to code and tests. Keep them.
- **Observed:** the history has been rewritten locally (`git reset`) by the user when a commit held changes that did not match its message. Check `git log` and `git status` again before each commit; do not assume your last commit is still there.

## Explanations and communication

- The user asks for changes to be explained. When first asked, the request was: **explain line by line, as to a beginner.**
- Define terms (fixture, rollback, unpacking and so on) when they come up, and say *why* the code does something, not only what it does.
- Short code excerpts followed by plain explanation, with tables for comparisons, have been used throughout.
- For status reports, be concise.

## Coding expectations

From the assessment:

- Clean, readable, maintainable code; SOLID principles; clear names; meaningful comments.

Established in the code:

- One job per file: router handles HTTP, `crud.py` handles the database, `schemas.py` validates, `models.py` defines tables.
- Request flow: router → schema → crud → model → database.
- Docstrings on modules, classes and functions; comments explain why.
- Type hints on function signatures.
- Imports ordered: standard library, third-party, local.

No formatter or linter is configured.

## Testing workflow (TDD)

The assessment requires a visible Red-Green-Refactor pattern in the commit history.

1. **Red:** write tests only. Run them and confirm they fail for the expected reason. Commit separately.
2. **Green:** implement just enough to pass. Run the whole suite. Commit separately.
3. **Refactor:** change structure, not behaviour. The suite stays green. Commit separately.

```bash
.venv/bin/python -m pytest -q
```

- Fixtures are in [tests/conftest.py](tests/conftest.py): `session_factory` (fresh SQLite file per test), `db` (a session) and `client` (`TestClient` using the test database). Tests never use `events.db`.
- Use dates relative to now, never fixed future dates.
- `@pytest.mark.parametrize` with readable `ids` for similar cases.
- A new, untracked test file must be `git add`ed, or a commit will silently leave it out.

## Git commit conventions

Format found in the history:

```
<type>: <description in lowercase> (<red|green|refactor>)

<optional: what changed or what is covered>

Used Claude to <what the AI did>

Co-authored-by: Claude <AI@users.noreply.github.com>
```

| Type | Used for | Suffix |
|---|---|---|
| `test` | Failing tests | `(red)` |
| `feat` | Implementation | `(green)` |
| `refactor` | No behaviour change | `(refactor)` |
| `chore` | Setup; also used for some early green commits | as applicable |
| `docs` | Documentation (one commit so far) | none |

- Use this trailer. It is what the history uses and it follows the assessment's format, so it takes priority over a coding tool's default attribution line.
- **Every commit made with AI help must have the co-author trailer** (assessment rule), and the body should say how the AI was used.
- The assessment asks for two empty lines before the trailer. Git's default message cleanup collapses them to one, which is what the existing commits show.

## Assessment rules that affect daily work

- AI chat history for **every** session must go in `prompts/`, exactly as exported. No summarising, editing or converting. Only credentials, personal information and local file paths may be redacted.
- Do not copy code from other repositories.
- Do not put local absolute paths or personal details in committed files.

## Unknown preferences

Nothing has been said about pushing, branching (all work so far is on `main`), pull requests, frontend tooling or design style. Ask when it matters.
