from datetime import datetime, timezone
from decimal import Decimal

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import Event

def test_event_can_be_saved_and_gets_an_id(session_factory):
    # asks for session factory
    # testing the db part 

    # open a session - opens a convo with practice db
    db = session_factory() 

    # create an event
    event = Event(
        event_code="CON-001",
        name="Musical Night II",
        venue="City Hall",
        category="concert",
        date_time=datetime(2027, 2, 2, 13, 0, tzinfo=timezone.utc),
        ticket_price=Decimal("499.00"),
        available_seats=200
    )

    # save
    db.add(event)
    db.commit()

    # assert to check result
    assert event.id is not None

    # close the session
    db.close()


def test_two_events_cannot_share_an_event_code(session_factory):
    db = session_factory()

    first = Event(
        event_code="CON-001",
        name="Musical Night II",
        venue="City Hall",
        category="concert",
        date_time=datetime(2027, 2, 2, 13, 0, tzinfo=timezone.utc),
        ticket_price=Decimal("499.00"),
        available_seats=200,
    )

    db.add(first)
    db.commit()

    second = Event(
        event_code="CON-001",
        name="Jazz Evening",
        venue="Town Square",
        category="concert",
        date_time=datetime(2027, 3, 3, 18, 0, tzinfo=timezone.utc),
        ticket_price=Decimal("299.00"),
        available_seats=100,
    )

    db.add(second)

    # tries to save second event with the same event-code
    # expects it to refuse
    # here getting an error -> good test as that means the model refues to save same event-codes
    with pytest.raises(IntegrityError):
        db.commit()

    db.close()


