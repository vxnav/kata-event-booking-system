from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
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


def test_event_can_be_saved_and_gets_an_id(session_factory):
    # asks for session factory
    # testing the db part 

    # open a session - opens a convo with practice db
    db = session_factory() 

    # create an event
    event = make_event()

    # save
    db.add(event)
    db.commit()

    # assert to check result
    assert event.id is not None

    # close the session
    db.close()


def test_two_events_cannot_share_an_event_code(session_factory):
    db = session_factory()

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

    db.close()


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
def test_database_rejects_invalid_event_field(session_factory, field, bad_value):
    db = session_factory()
    # builds a valid event with just that particular field broken
    # eg, first case: make_event(ticket_price=Decimal("-1.00"))
    db.add(make_event(**{field: bad_value}))

    with pytest.raises(IntegrityError):
        db.commit()

    db.close()


def test_event_time_is_returned_in_utc(session_factory):
    india = timezone(timedelta(hours=5, minutes=30))
    db = session_factory()

    # saves an event at 18:30 IST ( = 13:00 UTC)
    event = make_event(date_time=datetime(2027, 3, 15, 18, 30, tzinfo=india))
    db.add(event)
    db.commit()
    event_id = event.id
    db.close()

    # A new session reads the value back from the database, not from memory
    db = session_factory()
    saved = db.get(Event, event_id)

    # got: 2027-03-15 18:30
    # expected: 2027-03-15 13:00 UTC
    assert saved.date_time == datetime(2027, 3, 15, 13, 0, tzinfo=timezone.utc)
    assert saved.date_time.tzinfo == timezone.utc

    db.close()


# saves 2 events (ID 1 and 2), deletes event 2 then saves a new one
def test_event_id_is_not_reused_after_delete(session_factory):
    db = session_factory()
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
    # got: 2 > 2
    assert replacement.id > deleted_id

    db.close()
