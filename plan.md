# Event Booking System API: Phase 1 Plan

## 1. Goal

Build a working backend that can add, list, update and delete events, with data saved in SQLite.

**Tech stack:** Python, FastAPI, Pydantic (v2), SQLAlchemy ORM (2.x), SQLite.

**Not in this phase:** login and registration, JWT, user roles, bookings, adding or cancelling seats, transaction management, event search and any frontend.

> Because there is no login yet, anyone who can reach the API can add, change or delete events. Run it only on your own machine until login and roles are added.

## 2. Project structure

```
event-booking-api/
├── app/
│   ├── __init__.py
│   ├── main.py          # Starts the app, creates tables, connects the routes
│   ├── database.py      # Database connection and session
│   ├── models.py        # Database table (SQLAlchemy)
│   ├── schemas.py       # Request and response rules (Pydantic)
│   ├── crud.py          # Functions that read and write the database
│   └── routers/
│       ├── __init__.py
│       └── events.py    # Event endpoints
├── tests/
│   └── test_events.py
├── requirements.txt
└── README.md            # How to set up and run
```

How a request moves through the app:

**Request → router → schema checks the data → crud → model → database**

Each file has one job. The router deals with HTTP (including status codes), and `crud.py` deals with the database. Later phases can add new files (for users and bookings) without reorganising these.

## 3. Database setup (`database.py`)

- Use a local file, `events.db`.
- Create one engine and a session factory.
- Set `check_same_thread=False`, which SQLite needs when used with FastAPI.
- Provide a `get_db()` function that opens a session for each request and closes it afterwards.
- Create the tables automatically when the app starts. No migration tool for now, so if the model changes during development, delete `events.db` and restart.

## 4. Event model (`models.py`)

Table name: `events`. Every field is required.

| Field | Column name | Type | Database rule |
|---|---|---|---|
| ID | `id` | Integer | Primary key, auto-generated, never reused |
| Event code | `event_code` | String (20) | **Unique**, ignores upper/lower case |
| Name | `name` | String (200) | Not empty |
| Venue | `venue` | String (200) | Not empty |
| Category | `category` | String (20) | Required |
| Date and time | `date_time` | DateTime | Stored in UTC, indexed |
| Ticket price | `ticket_price` | Numeric (10, 2) | Zero or more |
| Available seats | `available_seats` | Integer | Zero or more |

**Event code uniqueness** is enforced by a unique constraint in the database itself. Even if two requests arrive at the same moment, the database accepts only one. The app catches that error, undoes the failed save and returns `409 Conflict`.

## 5. Schemas and validation (`schemas.py`)

| Schema | Used for |
|---|---|
| `EventBase` | Fields and rules shared by the others |
| `EventCreate` | Body for adding an event |
| `EventUpdate` | Body for updating an event |
| `EventResponse` | What the API sends back (includes `id`) |

Rules:

- **Event code:** 3 to 20 characters; letters, numbers and hyphens only; saved in capitals.
- **Name and venue:** 1 to 200 characters; extra spaces trimmed; blank values rejected.
- **Category:** one of `concert`, `conference`, `sports`, `theatre`.
- **Date and time:** must include a time zone, for example `2027-03-15T18:30:00+05:30`. Must be in the future when creating an event.
- **Ticket price:** 0 or more, at most 2 decimal places. Returned as text, for example `"499.00"`, to keep it exact.
- **Available seats:** a whole number, 0 or more.
- Unknown fields are rejected, and `id` cannot be set by the client.

## 6. CRUD functions (`crud.py`)

| Function | What it does |
|---|---|
| `create_event` | Saves a new event |
| `get_event` | Finds one event by ID |
| `get_upcoming_events` | Lists future events, soonest first |
| `update_event` | Replaces an event's details |
| `delete_event` | Removes an event |

## 7. API endpoints (`routers/events.py`)

| Method and path | Purpose | Success | Errors |
|---|---|---|---|
| `POST /api/events` | Add an event | `201 Created` | `409` duplicate code, `422` invalid data |
| `GET /api/events` | List upcoming events | `200 OK` (empty list if none) | none expected |
| `PUT /api/events/{id}` | Update an event | `200 OK` | `404` not found, `409` duplicate code, `422` invalid data |
| `DELETE /api/events/{id}` | Delete an event | `204 No Content` | `404` not found, `422` ID is not a number |

`PUT` expects **all** event fields, not only the ones being changed.

Example request body for `POST` and `PUT`:

```json
{
  "event_code": "CON-001",
  "name": "Winter Music Night",
  "venue": "City Hall",
  "category": "concert",
  "date_time": "2027-03-15T18:30:00+05:30",
  "ticket_price": "499.00",
  "available_seats": 200
}
```

## 8. Build steps

1. Create the folders, `requirements.txt` (`fastapi`, `uvicorn`, `sqlalchemy`, `pydantic`, `pytest`, `httpx`) and a virtual environment.
2. Write `database.py`.
3. Write `models.py`.
4. Write `schemas.py`.
5. Write `crud.py`.
6. Write `routers/events.py` and `main.py`.
7. Write the tests and `README.md`.
8. Run the app with `uvicorn app.main:app --reload` and try each endpoint at `/docs`.

## 9. How we know it works

Tests use a separate temporary database, so real data is not touched.

- Adding a valid event returns `201` and the event appears in the list.
- Reusing an event code, even in different capitals, returns `409`.
- Missing fields, blank text, a negative price or seat count, an unknown category or a past date returns `422`.
- Updating changes the saved data.
- Changing an event's code to another event's code returns `409`.
- Updating or deleting a missing event returns `404`.
- Deleting returns `204` and the event no longer appears.
- Past events are left out of the list.
- Events are still there after restarting the app.

## 10. Later phases

1. Event search by name, venue, category, date range and price range.
2. Registration, login, JWT and admin-only access.
3. Booking, cancelling, viewing your bookings and adding seats, with transaction handling so seats cannot be oversold.
