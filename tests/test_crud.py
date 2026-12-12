from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
# tools for writing db query in Python
from sqlalchemy import func, select

from app import crud
from app.models import Event
from app.schemas import EventCreate

FUTURE = datetime.now(timezone.utc) + timedelta(days=30)


def new_event(**overrides):
    """A valid, already-checked EventCreate. Override any field."""
    fields = {
        "event_code": "CON-001",
        "name": "Winter Music Night",
        "venue": "City Hall",
        "category": "concert",
        "date_time": FUTURE,
        "ticket_price": Decimal("499.00"),
        "available_seats": 200,
    }
    fields.update(overrides)
    return EventCreate(**fields)

# SELECT COUNT * FROM events
def count_events(db):
    return db.scalar(select(func.count()).select_from(Event))


# --- create_event ---


def test_create_event_returns_the_saved_event_with_an_id(db):
    event = crud.create_event(db, new_event())

    # checking every field
    assert event.id is not None
    assert event.event_code == "CON-001"
    assert event.name == "Winter Music Night"
    assert event.venue == "City Hall"
    assert event.category == "concert"
    assert event.date_time == FUTURE
    assert event.ticket_price == Decimal("499.00")
    assert event.available_seats == 200


def test_create_event_is_stored_in_the_database(db, session_factory):
    event = crud.create_event(db, new_event())

    # A new session proves it was committed, not just held in memory.
    with session_factory() as fresh:
        saved = fresh.get(Event, event.id)

        assert saved is not None
        assert saved.name == "Winter Music Night"


def test_create_event_with_duplicate_code_raises(db):
    crud.create_event(db, new_event())

    with pytest.raises(crud.DuplicateEventCodeError):
        crud.create_event(db, new_event(name="Jazz Evening"))


def test_duplicate_code_check_ignores_case(db):
    crud.create_event(db, new_event(event_code="CON-001"))

    with pytest.raises(crud.DuplicateEventCodeError):
        crud.create_event(db, new_event(event_code="con-001"))


def test_failed_create_is_undone_and_session_still_works(db):
    crud.create_event(db, new_event())

    with pytest.raises(crud.DuplicateEventCodeError):
        crud.create_event(db, new_event())

    # The session must still be usable after the failed save.
    crud.create_event(db, new_event(event_code="CON-002"))

    assert count_events(db) == 2


# --- get_event ---


def test_get_event_returns_the_event_with_that_id(db):
    crud.create_event(db, new_event(event_code="CON-001"))
    wanted = crud.create_event(db, new_event(event_code="CON-002"))

    found = crud.get_event(db, wanted.id)

    assert found.id == wanted.id
    assert found.event_code == "CON-002"


def test_get_event_returns_none_for_a_missing_id(db):
    assert crud.get_event(db, 999) is None


# --- get_upcoming_events ---


def save_past_event(db, **overrides):
    """Save an event that has already happened.

    EventCreate rejects past dates, so this goes straight to the model.
    """
    fields = new_event().model_dump()
    fields["date_time"] = datetime.now(timezone.utc) - timedelta(days=1)
    fields.update(overrides)
    db.add(Event(**fields))
    db.commit()


def test_get_upcoming_events_returns_an_empty_list_when_there_are_none(db):
    assert crud.get_upcoming_events(db) == []


def test_get_upcoming_events_leaves_out_past_events(db):
    save_past_event(db, event_code="OLD-001")
    crud.create_event(db, new_event(event_code="NEW-001"))

    events = crud.get_upcoming_events(db)

    assert [event.event_code for event in events] == ["NEW-001"]


def test_get_upcoming_events_lists_the_soonest_first(db):
    # loop saves 3 events: 30, 10 and 50 days ahead
    # Saved out of order, so insertion order cannot pass the test by accident.
    for code, days in [("LATER", 30), ("SOONEST", 10), ("LATEST", 50)]:
        date_time = datetime.now(timezone.utc) + timedelta(days=days)
        crud.create_event(db, new_event(event_code=code, date_time=date_time))

    events = crud.get_upcoming_events(db)

    assert [event.event_code for event in events] == ["SOONEST", "LATER", "LATEST"]
