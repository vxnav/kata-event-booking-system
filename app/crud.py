"""Functions that read and write events in the database.

The router deals with HTTP; this module deals only with the database.
"""

from datetime import datetime, timezone

from sqlalchemy import Select, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Event
from app.schemas import EventCreate, EventSearch, EventUpdate


class DuplicateEventCodeError(Exception):
    """Raised when an event code is already used by another event."""


def _save(db: Session, event: Event) -> Event:
    """Commit a new or changed event and return it as stored.

    Raises DuplicateEventCodeError if another event already has its code.
    """
    # Read before committing: rolling back an update restores the old code.
    code = event.event_code
    try:
        db.commit()
    except IntegrityError as error:
        # Undo the failed save so the session can be used again.
        db.rollback()
        raise DuplicateEventCodeError(
            f"Event code '{code}' already exists"
        ) from error
    db.refresh(event)
    return event


def create_event(db: Session, data: EventCreate) -> Event:
    """Save a new event and return it with its database-assigned id.

    Uniqueness of the event code is left to the database's unique constraint,
    so two requests arriving at the same moment cannot both succeed.
    """

    # turns Pydantic object into plain dictionary
    event = Event(**data.model_dump())
    db.add(event)
    return _save(db, event)


def get_event(db: Session, event_id: int) -> Event | None:
    """Return the event with this id, or None if there is no such event."""
    return db.get(Event, event_id)


def _upcoming_query() -> Select[Event]:
    """Build the query for events that have not started yet, soonest first."""
    now = datetime.now(timezone.utc)
    # SELECT * FROM events WHERE date_time > :now ORDER BY date_time
    return select(Event).where(Event.date_time > now).order_by(Event.date_time)


def get_upcoming_events(db: Session) -> list[Event]:
    """Return events that have not started yet, soonest first."""
    return list(db.scalars(_upcoming_query()))


def search_events(db: Session, filters: EventSearch) -> list[Event]:
    """Return upcoming events that match every filter given, soonest first."""
    query = _upcoming_query()
    # Each .where() adds one more condition, joined with AND.
    # autoescape makes "%" and "_" ordinary text instead of wildcards.
    if filters.name:
        query = query.where(Event.name.icontains(filters.name, autoescape=True))
    if filters.venue:
        query = query.where(Event.venue.icontains(filters.venue, autoescape=True))
    if filters.category:
        query = query.where(Event.category == filters.category)
    if filters.date_from:
        query = query.where(Event.date_time >= filters.date_from)
    if filters.date_to:
        query = query.where(Event.date_time <= filters.date_to)
    if filters.min_price is not None:
        query = query.where(Event.ticket_price >= filters.min_price)
    if filters.max_price is not None:
        query = query.where(Event.ticket_price <= filters.max_price)
    return list(db.scalars(query))


def update_event(db: Session, event_id: int, data: EventUpdate) -> Event | None:
    """Replace an event's details.

    Returns the updated event, or None if there is no event with this id.
    """
    event = db.get(Event, event_id)
    if event is None:
        return None
    for field, value in data.model_dump().items():
        setattr(event, field, value)
    return _save(db, event)


def delete_event(db: Session, event_id: int) -> bool:
    """Delete an event. Returns False if there is no event with this id."""
    event = db.get(Event, event_id)
    if event is None:
        return False
    db.delete(event)
    db.commit()
    return True
