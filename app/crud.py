"""Functions that read and write events in the database.

The router deals with HTTP; this module deals only with the database.
"""

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Event
from app.schemas import EventCreate


class DuplicateEventCodeError(Exception):
    """Raised when an event code is already used by another event."""


def create_event(db: Session, data: EventCreate) -> Event:
    """Save a new event and return it with its database-assigned id.

    Uniqueness of the event code is left to the database's unique constraint,
    so two requests arriving at the same moment cannot both succeed.
    """

    # turns Pydantic object into plain dictionary
    event = Event(**data.model_dump())
    db.add(event)
    try:
        db.commit()
    except IntegrityError as error:
        # Undo the failed save so the session can be used again.
        db.rollback()
        raise DuplicateEventCodeError(
            f"Event code '{data.event_code}' already exists"
        ) from error
    db.refresh(event)
    return event
