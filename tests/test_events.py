from datetime import datetime, timezone
from decimal import Decimal

# doesn't exist yet - red test - makes the test fail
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


