from datetime import datetime, timezone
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


