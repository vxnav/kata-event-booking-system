from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.models import Event
from app.schemas import EventCreate, EventResponse, EventUpdate

# Why not a fixed date like 2027-02-02? 
# A fixed date like 2027-02-02 is not chosen as one day that date will be in the past, 
# and the "future date" test would suddenly fail, even though nothing in the code changed. 
# Working the date out from "now" keeps the test correct forever
FUTURE = datetime.now(timezone.utc) + timedelta(days=30)
PAST = datetime.now(timezone.utc) - timedelta(days=1)

# works like make_event() in test_events.py 
# creates a valid request body that you may override one field at a time
def valid_payload(**overrides):
    """A valid request body, as a client would send it. Override any field."""
    # JSON format: key-value pairs
    payload = {
        "event_code": "CON-001",
        "name": "Winter Music Night",
        "venue": "City Hall",
        "category": "concert",
        "date_time": FUTURE.isoformat(), # turns date into text
        "ticket_price": "499.00",
        "available_seats": 200,
    }
    payload.update(overrides)
    return payload


# --- A valid request ---

# these tests dont ask for session_factory as schemas dont touch dbs at all
# only responsible for checking the data

# not accepted as EventCreate schema doesn't exist yet
def test_valid_payload_is_accepted():
    # EventCreate runs all checks
    # if invalid, it raises ValidationError
    # otherwise checked  object stored in event
    event = EventCreate(**valid_payload())

    assert event.event_code == "CON-001"
    assert event.name == "Winter Music Night"
    assert event.category == "concert"
    # sent the price as text but expect a decimal back
    # checks that schema converts text into proper number
    assert event.ticket_price == Decimal("499.00")
    assert event.available_seats == 200


# to run multiple similar tests without duplicating code
# keys represent the 7 field names - event_code, name, venue...
# parametrize runs this test 7 times, once per field name
# if a field is ever added to valid_payload, it is tested automatically
@pytest.mark.parametrize("field", list(valid_payload().keys()))
def test_missing_field_is_rejected(field):
    payload = valid_payload()
    # removes one field at each iteration for 7 iterations
    del payload[field]

    # schema must fail as every field is required
    with pytest.raises(ValidationError):
        EventCreate(**payload)


# --- Event code ---

# needed test as SQLite will treate "con-001" and "CON-001" as different
def test_event_code_is_saved_in_capitals():
    # sends code in small letters
    event = EventCreate(**valid_payload(event_code="con-001"))

    # expects capital letters back
    assert event.event_code == "CON-001"


# six bad codes
@pytest.mark.parametrize(
    "code",
    ["AB", "A" * 21, "CON 001", "CON_001", "CON@1", ""],
    ids=["too-short", "too-long", "space", "underscore", "symbol", "empty"],
)
def test_invalid_event_code_is_rejected(code):
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(event_code=code))


# --- Name and venue ---

# runs twice: field = "name", field = "venue"
@pytest.mark.parametrize("field", ["name", "venue"])
def test_name_and_venue_are_trimmed(field):
    event = EventCreate(**valid_payload(**{field: "  City Hall  "}))

    # get the attribute named by field from event
    assert getattr(event, field) == "City Hall"


# 4 runs
# name = "", " "; venue = "", " "
@pytest.mark.parametrize("field", ["name", "venue"])
@pytest.mark.parametrize("value", ["", "   "], ids=["empty", "only-spaces"])
def test_blank_name_and_venue_are_rejected(field, value):
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(**{field: value}))


# same edge as testing for event_code
@pytest.mark.parametrize("field", ["name", "venue"])
def test_name_and_venue_longer_than_200_characters_are_rejected(field):
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(**{field: "A" * 201}))


# --- Category ---


# runs for 4 times. one time for each category
@pytest.mark.parametrize("category", ["concert", "conference", "sports", "theatre"])
def test_allowed_categories_are_accepted(category):
    event = EventCreate(**valid_payload(category=category))

    assert event.category == category


def test_unknown_category_is_rejected():
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(category="festival"))


# --- Date and time ---


def test_date_time_without_time_zone_is_rejected():
    with pytest.raises(ValidationError):
        # 18:30 where? 
        EventCreate(**valid_payload(date_time="2027-03-15T18:30:00"))


def test_date_time_in_the_past_is_rejected_when_creating():
    with pytest.raises(ValidationError):
        # PAST = yesterday
        # cannot add a new event that has already happened
        EventCreate(**valid_payload(date_time=PAST.isoformat()))


# only editing events in past is allowed
def test_date_time_in_the_past_is_allowed_when_updating():
    # plan.md §5: the future-date rule applies only when creating an event.
    event = EventUpdate(**valid_payload(date_time=PAST.isoformat()))

    assert event.date_time == PAST


# --- Ticket price ---


@pytest.mark.parametrize(
    "price",
    ["-1.00", "10.999"],
    ids=["negative", "three-decimals"],
)
def test_invalid_ticket_price_is_rejected(price):
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(ticket_price=price))


# boundary checks
@pytest.mark.parametrize("price", ["0", "0.00", "499.5"])
def test_valid_ticket_price_is_accepted(price):
    event = EventCreate(**valid_payload(ticket_price=price))

    assert event.ticket_price == Decimal(price)


# --- Available seats ---


@pytest.mark.parametrize(
    "seats",
    [-1, 2.5],
    ids=["negative", "not-whole-number"],
)
def test_invalid_available_seats_are_rejected(seats):
    with pytest.raises(ValidationError):
        EventCreate(**valid_payload(available_seats=seats))


def test_zero_available_seats_is_accepted():
    event = EventCreate(**valid_payload(available_seats=0))

    assert event.available_seats == 0


# --- Unknown fields ---
# needed as Pydantic quietly ignores fields it doesn't know

# parametrizing over classes schema takes values of EventCreate on some runs and EventUpdate on others
# 4 runs
# EventCreate(id=5)
# database chooses the id not the client so this action should be rejected
@pytest.mark.parametrize("schema", [EventCreate, EventUpdate])
@pytest.mark.parametrize(
    "extra",
    [{"id": 5}, {"organiser": "Someone"}],
    ids=["id", "unknown-field"],
)
def test_unknown_fields_and_id_are_rejected(schema, extra):
    with pytest.raises(ValidationError):
        schema(**valid_payload(**extra))


# --- Update needs every field (PUT replaces the whole event) ---

# different from the create test as this one tests missing field during update
def test_update_with_missing_field_is_rejected():
    payload = valid_payload()
    del payload["venue"]

    with pytest.raises(ValidationError):
        EventUpdate(**payload)


# --- Response ---


def test_response_includes_id_and_returns_price_as_text():
    # Event model object
    event = Event(
        id=1,
        event_code="CON-001",
        name="Winter Music Night",
        venue="City Hall",
        category="concert",
        date_time=FUTURE,
        ticket_price=Decimal("499"),
        available_seats=200,
    )

    # reads the attributes of the db object and builds a response
    body = EventResponse.model_validate(event).model_dump(mode="json")

    assert body["id"] == 1
    # making sure schema formats tge price
    assert body["ticket_price"] == "499.00"


# --- Upper limits ---

# 99,999,999.99 is the most that the price column, Numeric(10, 2), can hold.
@pytest.mark.parametrize(
    "field, value",
    [("ticket_price", "100000000.00"), ("available_seats", 1_000_001)],
    ids=["price-too-large", "too-many-seats"],
)
@pytest.mark.parametrize("schema", [EventCreate, EventUpdate])
def test_numbers_above_the_limit_are_rejected(schema, field, value):
    with pytest.raises(ValidationError):
        schema(**valid_payload(**{field: value}))


@pytest.mark.parametrize(
    "field, value",
    [("ticket_price", "99999999.99"), ("available_seats", 1_000_000)],
    ids=["highest-price", "most-seats"],
)
def test_numbers_at_the_limit_are_accepted(field, value):
    event = EventCreate(**valid_payload(**{field: value}))

    assert getattr(event, field) == Decimal(value)

