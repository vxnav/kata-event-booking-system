from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError

from app.models import Event

# helper function
def make_event(**overrides):
    """Build a valid Event. Pass any field to replace its default value."""
    fields = {
        "event_code": "CON-001",
        "name": "Musical Night II",
        "venue": "City Hall",
        "category": "concert",
        "date_time": datetime(2027, 2, 2, 13, 0, tzinfo=timezone.utc),
        "ticket_price": Decimal("499.00"),
        "available_seats": 200,
    }
    fields.update(overrides)
    # unpacking of dictionary
    return Event(**fields)


def test_event_can_be_saved_and_gets_an_id(db):
    # db = an open session on the practice db (from conftest.py)

    # create an event
    event = make_event()

    # save
    db.add(event)
    db.commit()

    # assert to check result
    assert event.id is not None


def test_two_events_cannot_share_an_event_code(db):
    first = make_event()

    db.add(first)
    db.commit()

    second = make_event(name="Jazz Eve", venue="Town Square")

    db.add(second)

    # tries to save second event with the same event-code
    # expects it to refuse
    # here getting an error -> good test as that means the model refues to save same event-codes
    with pytest.raises(IntegrityError):
        db.commit()


# instead of writing identical tests, we write one and run it 4 times
# parametrize runs the test four times
@pytest.mark.parametrize(
    # two inputs that the test receives
    # field - to break, bad value - to use
    "field, bad_value",
    [
        ("ticket_price", Decimal("-1.00")),
        ("available_seats", -1),
        ("name", ""),
        ("venue", ""),
    ],
    # gives each run a readable name in the output
    ids=["negative-price", "negative-seats", "empty-name", "empty-venue"],
)
def test_database_rejects_invalid_event_field(db, field, bad_value):
    # builds a valid event with just that particular field broken
    # eg, first case: make_event(ticket_price=Decimal("-1.00"))
    db.add(make_event(**{field: bad_value}))

    with pytest.raises(IntegrityError):
        db.commit()


def test_event_time_is_returned_in_utc(db, session_factory):
    india = timezone(timedelta(hours=5, minutes=30))

    # saves an event at 18:30 IST ( = 13:00 UTC)
    event = make_event(date_time=datetime(2027, 3, 15, 18, 30, tzinfo=india))
    db.add(event)
    db.commit()

    # A new session reads the value back from the database, not from memory
    with session_factory() as fresh:
        saved = fresh.get(Event, event.id)

        # expected: 2027-03-15 13:00 UTC
        assert saved.date_time == datetime(2027, 3, 15, 13, 0, tzinfo=timezone.utc)
        assert saved.date_time.tzinfo == timezone.utc


# saves 2 events (ID 1 and 2), deletes event 2 then saves a new one
def test_event_id_is_not_reused_after_delete(db):
    db.add(make_event(event_code="CON-001"))
    newest = make_event(event_code="CON-002")
    db.add(newest)
    db.commit()
    deleted_id = newest.id

    db.delete(newest)
    db.commit()

    replacement = make_event(event_code="CON-003")
    db.add(replacement)
    db.commit()

    # expected: 3 > 2 to pass
    assert replacement.id > deleted_id


def test_event_codes_that_differ_only_in_case_clash(db):
    db.add(make_event(event_code="CON-001"))
    db.commit()

    # Added straight to the model, so the schema cannot upper-case it first
    db.add(make_event(event_code="con-001"))

    with pytest.raises(IntegrityError):
        db.commit()


def test_date_time_is_indexed(db):
    # inspect() reads the real table structure from the database
    indexes = inspect(db.get_bind()).get_indexes("events")

    assert ["date_time"] in [index["column_names"] for index in indexes]
