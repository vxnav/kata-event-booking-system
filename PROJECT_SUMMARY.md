# Project Summary: Event Ticket Booking System

Project reference. For the current state of work, see [HANDOFF.md](HANDOFF.md). For working rules, see [AGENTS.md](AGENTS.md). Statuses below were verified against the code on 2026-12-22.

## 1. Overview and objectives

A TDD kata (Incubyte assessment): design, build and test a full-stack event ticket booking system. It assesses API development, database management, frontend, testing and modern workflows, including transparent use of AI tools.

## 2. Assessment requirements

Taken from the assessment PDF, which is not stored in the repository.

### 2.1 Backend API (RESTful)

- **Technology:** one of Node.js/TypeScript (Express/NestJS), Python (Django/FastAPI) or Ruby (Rails). This project uses Python with FastAPI.
- **Database:** must connect to a database (for example PostgreSQL, MongoDB, SQLite). In-memory is not sufficient.
- **Authentication:** users can register and log in; token-based authentication (for example JWT) secures certain endpoints.

| Group | Endpoint | Purpose |
|---|---|---|
| Auth | `POST /api/auth/register` | Register |
| Auth | `POST /api/auth/login` | Log in |
| Events (protected) | `POST /api/events` | Add an event (admin only) |
| Events (protected) | `GET /api/events` | List all upcoming events |
| Events (protected) | `GET /api/events/search` | Search by name, venue, category, date range or price range |
| Events (protected) | `PUT /api/events/:id` | Update an event (admin only) |
| Events (protected) | `DELETE /api/events/:id` | Delete an event (admin only) |
| Bookings (protected) | `POST /api/events/:id/book` | Book tickets, body e.g. `{ "tickets": 2 }`; seats available decrease by that amount |
| Bookings (protected) | `POST /api/events/:id/add-seats` | Add seats, body e.g. `{ "seats": 50 }` (admin only) |
| Bookings (protected) | `GET /api/bookings/me` | The logged-in user's bookings |
| Bookings (protected) | `POST /api/bookings/:id/cancel` | Cancel a booking (only its owner) |

Each event has a unique ID, event code, name, venue, category (e.g. concert, conference, sports, theatre), date and time, ticket price and number of seats available.

### 2.2 Business rules

- **Unique event code:** no two events share one. Adding or updating with an existing code is rejected with a clear error.
- **Ticket count:** a whole number, at least 1, not more than the seats available. Invalid requests are rejected with a clear error and seats do not change.
- **No past events:** an event whose date and time have passed cannot be booked.
- **Booking record:** every successful booking stores the user, event, number of tickets, total price (ticket price at booking time × tickets), booking date and time, and status (confirmed or cancelled).
- **Cancellation:** only by the user who booked, only before the event starts. It marks the booking cancelled and returns its tickets to the seats available. A booking cannot be cancelled twice.

### 2.3 Frontend

A modern single-page application using HTML5, CSS3, Tailwind and React, with:

- Registration and login forms.
- A dashboard or homepage showing all upcoming events.
- Search and filtering.
- A "Book" button on each event that lets the user choose the number of tickets; disabled if sold out or already started.
- A "My Bookings" page with a "Cancel" button on bookings that can still be cancelled.
- For admins: forms to add, update and delete events, and to add seats.
- Design: visually appealing, responsive, a great user experience; a chance to show creativity.

### 2.4 Process

- **TDD:** tests before implementation; a clear Red-Green-Refactor pattern in the commit history, especially for backend logic; high coverage with meaningful tests.
- **Clean code:** readable, maintainable, SOLID and other good practices, meaningful comments, clear names.
- **Git:** frequent commits with clear, descriptive messages that tell the development story.

### 2.5 AI usage policy

- Every commit made with AI help adds the AI as co-author: two empty lines at the end of the message, then `Co-authored-by: AI Tool Name <AI@users.noreply.github.com>`.
- `README.md` has a detailed **"My AI Usage"** section: which tools, how they were used, and a reflection on their effect on the workflow.
- Be ready to discuss AI usage in the interview.

### 2.6 Deliverables

- A public Git repository link, or a Git bundle.
- `README.md` with: project explanation; setup and run instructions for backend and frontend; screenshots of the final application; "My AI Usage".
- A test report showing the test results.
- A `prompts/` folder at the root with the AI chat history of **every** session, exactly as the tool exports it (.md, .json, .jsonl, .txt) or as public share links. Not summarised, edited or converted (may lead to immediate rejection). Credentials, personal information and local file paths may be redacted. If a tool cannot export, paste complete conversations and name the tool.
- Optional bonus: a deployed live application (Vercel, Netlify, Heroku, AWS).
- **Fresh repository:** the first commit must be dated after the assessment was received; no repository reused from an earlier Incubyte assessment.
- **Plagiarism** is forbidden.

### 2.7 Submission

Either share the public GitHub link, or:

```bash
git bundle create <your-full-name>.bundle --all   # after committing everything
git bundle verify <your-full-name>.bundle         # should report the bundle is okay
```

then upload the bundle at the link given with the assessment.

## 3. Tech stack

| Layer | Current | Version |
|---|---|---|
| Language | Python | 3.14.4 (local virtual environment; not pinned in the repo) |
| Web framework | FastAPI | 0.167.0 |
| Server | Uvicorn | 0.56.0 |
| ORM | SQLAlchemy | 2.1.10 |
| Validation | Pydantic, email-validator | 2.14.4, 2.4.0 |
| Database | SQLite (`events.db`, git-ignored) | |
| Tests | pytest, httpx (`TestClient`) | 9.2.0, 0.29.0 |
| Frontend | Not started (React and Tailwind required) | |

No coverage tool is installed yet.

## 4. Architecture and folders

```
.
├── app/
│   ├── main.py          # App, lifespan (creates tables), /health
│   ├── database.py      # Engine, session factory, Base, get_db
│   ├── models.py        # Event and User tables, UTCDateTime type
│   ├── schemas.py       # Event schemas, UserBase
│   ├── crud.py          # Event database functions
│   └── routers/
│       └── events.py    # The five event endpoints
├── tests/
│   ├── conftest.py          # session_factory, db, client fixtures
│   ├── test_health.py       # /health
│   ├── test_events.py       # Model tests (despite the name)
│   ├── test_schemas.py      # Validation tests
│   ├── test_crud.py         # CRUD tests
│   ├── test_events_api.py   # Endpoint tests
│   ├── test_startup.py      # Tables created at startup
│   ├── test_users.py        # User table tests
│   └── test_user_schemas.py # User detail validation tests
├── plan.md              # Phase 1 specification
├── pytest.ini
├── requirements.txt
└── README.md            # Empty
```

Planned but not present: the frontend, `prompts/`.

Request flow:

**request → router → schema → crud → model → database**

### crud.py

| Function | Returns |
|---|---|
| `create_event(db, data)` | The saved `Event` |
| `get_event(db, event_id)` | `Event` or `None` |
| `get_upcoming_events(db)` | Future events, soonest first |
| `search_events(db, filters)` | Future events matching all filters, soonest first |
| `update_event(db, event_id, data)` | Updated `Event` or `None` |
| `delete_event(db, event_id)` | `True` or `False` |

`create_event` and `update_event` raise `DuplicateEventCodeError`, via the shared `_save` helper.

## 5. Database models and relationships

Two tables exist: `events` and `users`.

| Column | Type | Rule in the database |
|---|---|---|
| `id` | Integer | Primary key, `AUTOINCREMENT` (never reused) |
| `event_code` | String(20) | Unique, ignoring upper/lower case (`NOCASE`) |
| `name` | String(200) | `trim(name) != ''` |
| `venue` | String(200) | `trim(venue) != ''` |
| `category` | String(20) | Required |
| `date_time` | `UTCDateTime` | Required; indexed |
| `ticket_price` | Numeric(10,2) | `>= 0` |
| `available_seats` | Integer | `>= 0` |

All columns are required. SQLite does not enforce the string lengths or numeric precision.

### `users`

| Column | Type | Rule in the database |
|---|---|---|
| `id` | Integer | Primary key, `AUTOINCREMENT` (never reused) |
| `username` | String(30) | Unique, ignoring case (`NOCASE`); `trim(username) != ''` |
| `email` | String(254) | Unique, ignoring case (`NOCASE`); `trim(email) != ''` |
| `hashed_password` | String(255) | Not empty. Only a hash is stored, never the password |
| `role` | String(10) | `'admin'` or `'user'`; defaults to `user` |
| `registered_at` | `UTCDateTime` | Set to the current UTC time when the user is saved |

The schema checks come first (`UserBase`: username 3 to 30 letters, numbers or underscores; valid email, saved in lower case; `role` not accepted). The database rules are a second layer for data that skips the schema.

**Relationships: none yet.** The requirements imply a bookings table linking a user to an event, storing tickets, total price, booking time and status. It has not been designed. Deciding what happens to bookings when an event is deleted will be part of that design.

## 6. Architectural decisions and reasoning

| Decision | Reasoning |
|---|---|
| Separate router, schema, crud and model layers | One job per file; later features can be added without reorganising |
| Event code uniqueness enforced by a database constraint, not a prior lookup | Two simultaneous requests cannot both succeed |
| `crud` raises `DuplicateEventCodeError`, not `IntegrityError` | The router can return `409` without knowing about SQLAlchemy |
| Roll back after a failed commit | Keeps the session usable and the old data intact |
| `UTCDateTime` column type | SQLite drops time zones; values are stored as UTC and returned marked as UTC |
| `sqlite_autoincrement` | A deleted event's ID is never given to a new event |
| Codes upper-cased in the schema, `NOCASE` in the database | `con-001` and `CON-001` are the same code, even for data that skips the schema |
| Future-date rule only on `EventCreate` | Past events can still be edited |
| `PUT` requires all fields | It replaces the whole event |
| Unknown fields rejected (`extra="forbid"`) | Pydantic would otherwise drop them silently; also stops clients setting `id` |
| Price is `Decimal` and returned as text | Keeps money exact |
| `events.db` path anchored to the project root | Does not depend on the working directory |
| No migration tool | Delete `events.db` and restart after model changes |
| `crud` returns `None`/`False` for a missing event | The router will turn these into `404` |
| Search returns only upcoming events | Matches the main list. Chosen in this project; the assessment does not say |
| `role` is not in `UserBase`, and unknown fields are rejected | Nobody can make themselves an admin by sending `role` |
| Username and email unique ignoring case (`NOCASE`) | `Asha` and `asha` cannot be two accounts, even for data that skips the schema |
| Email saved in lower case in the schema | One spelling per address |
| `User` table stores `hashed_password` only | The password itself is never saved |
| Role limited by a `CHECK` constraint | The database rejects any role other than `admin` or `user` |

Search parameters and matching rules are in `plan.md` section 7.

## 7. Requirement checklist

Legend: ✅ done and tested · 🟡 partial · ❌ not started

| Requirement | Status | Notes |
|---|---|---|
| Python/FastAPI backend | 🟡 | Health and all event endpoints |
| Persistent database | ✅ | Table created at startup (tested) |
| Register, log in, JWT | 🟡 | `User` table and `UserBase` only; no endpoints, hashing or JWT |
| Admin role | 🟡 | `role` column with a database check; not used to restrict anything yet |
| `POST /api/events` | 🟡 | Works; not yet protected or admin-only |
| `GET /api/events` | 🟡 | Works; not yet protected |
| `GET /api/events/search` | 🟡 | Works; not yet protected |
| `PUT /api/events/:id` | 🟡 | Works; not yet protected or admin-only |
| `DELETE /api/events/:id` | 🟡 | Works; not yet protected or admin-only |
| Protected event endpoints | ❌ | |
| Book, add seats, my bookings, cancel | ❌ | |
| Unique event code | ✅ | Database constraint ignores case; `POST` and `PUT` return `409` |
| Ticket count rule | ❌ | |
| No booking past events | ❌ | |
| Booking record | ❌ | |
| Cancellation rules | ❌ | |
| React/Tailwind SPA (all features) | ❌ | |
| TDD history | 🟡 | Followed so far |
| AI co-author trailers | 🟡 | Two commits fall short (see HANDOFF.md) |
| README with setup, screenshots, My AI Usage | ❌ | File is empty |
| Test report | ❌ | |
| `prompts/` chat history | ❌ | |
| Public repo or bundle | 🟡 | `origin` exists; most commits not pushed |
| Deployment (optional) | ❌ | |

## 8. Roadmap

1. **Phase 1, event API** (done): add, list, search, update and delete work, without login.
2. **Authentication** (started: `User` table and `UserBase` schema): password hashing, registration, login, JWT, admin-only access. Existing endpoint tests will need tokens.
3. **Bookings:** book, cancel, my bookings, add seats, with transaction handling so seats cannot be oversold.
4. **Frontend:** React and Tailwind single-page application.
5. **Delivery:** README, screenshots, test report, `prompts/`, optional deployment, submission.

Phases 2 to 5 have no detailed design yet beyond the user table above. Write one before starting each.
