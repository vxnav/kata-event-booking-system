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
