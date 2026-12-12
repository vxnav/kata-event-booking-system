"""Event endpoints. This module deals with HTTP; crud.py deals with the database."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Query, status
from sqlalchemy.orm import Session

from app import crud
from app.database import get_db
from app.schemas import EventCreate, EventResponse, EventSearch, EventUpdate

router = APIRouter(prefix="/api/events", tags=["events"])

DbSession = Annotated[Session, Depends(get_db)]

# The range of whole numbers SQLite can store. An id outside it would crash the query.
MIN_ID = -(2**63)
MAX_ID = 2**63 - 1
EventId = Annotated[int, Path(ge=MIN_ID, le=MAX_ID)]


def _not_found() -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, detail="Event not found")


@router.post("", response_model=EventResponse, status_code=status.HTTP_201_CREATED)
def add_event(data: EventCreate, db: DbSession):
    """Add a new event."""
    try:
        return crud.create_event(db, data)
    except crud.DuplicateEventCodeError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error)) from error


@router.get("", response_model=list[EventResponse])
def list_events(db: DbSession):
    """List upcoming events, soonest first."""
    return crud.get_upcoming_events(db)


@router.get("/search", response_model=list[EventResponse])
def search_events(filters: Annotated[EventSearch, Query()], db: DbSession):
    """List upcoming events that match every filter given."""
    return crud.search_events(db, filters)


@router.put("/{event_id}", response_model=EventResponse)
def update_event(event_id: EventId, data: EventUpdate, db: DbSession):
    """Replace an event's details."""
    try:
        event = crud.update_event(db, event_id, data)
    except crud.DuplicateEventCodeError as error:
        raise HTTPException(status.HTTP_409_CONFLICT, detail=str(error)) from error
    if event is None:
        raise _not_found()
    return event


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event(event_id: EventId, db: DbSession):
    """Delete an event."""
    if not crud.delete_event(db, event_id):
        raise _not_found()
