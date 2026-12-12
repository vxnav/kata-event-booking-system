"""Tests for the event endpoints: requests go in, status codes and JSON come out."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from app.models import Event

NOW = datetime.now(timezone.utc).replace(microsecond=0)

# in_days(30) = 30 days from now date as text
# in_days(-1) = yesterday date as text
def in_days(days):
    """An ISO 8601 time this many days from now (negative means the past)."""
    return (NOW + timedelta(days=days)).isoformat()


# a correct request body
def valid_payload(**overrides):
    """A valid request body, as a client would send it. Override any field."""
    payload = {
        "event_code": "CON-001",
        "name": "Winter Music Night",
        "venue": "City Hall",
        "category": "concert",
        "date_time": in_days(30),
        "ticket_price": "499.00",
        "available_seats": 200,
    }
    payload.update(overrides)
    return payload


def add_event(client, **overrides):
    """Add an event through the API, failing loudly if that does not work."""
    response = client.post("/api/events", json=valid_payload(**overrides))
    assert response.status_code == 201, response.text
    return response.json()


def add_past_event(db, **overrides):
    """Save an event that has already happened.

    The API rejects past dates, so this goes straight to the database.
    """
    # EventCreate rejects past dates with 422 but we cannot wait for time to pass for testing
    # so addition to database is made directly
    fields = valid_payload(**overrides)
    fields["date_time"] = NOW - timedelta(days=1)
    fields["ticket_price"] = Decimal(fields["ticket_price"])
    db.add(Event(**fields))
    db.commit()


def codes(response):
    """The event codes in a list response, in the order they were returned."""
    assert response.status_code == 200, response.text
    return [event["event_code"] for event in response.json()]


# --- POST /api/events ---


def test_add_event_returns_201_and_the_saved_event(client):
    response = client.post("/api/events", json=valid_payload(event_code="con-001"))

    assert response.status_code == 201
    body = response.json()
    assert isinstance(body["id"], int)
    assert body["event_code"] == "CON-001"
    assert body["name"] == "Winter Music Night"
    assert body["ticket_price"] == "499.00"
    assert body["available_seats"] == 200
    assert datetime.fromisoformat(body["date_time"]) == NOW + timedelta(days=30)


def test_added_event_appears_in_the_list(client):
    created = add_event(client)

    response = client.get("/api/events")

    assert response.json() == [created]


def test_add_event_with_a_used_code_returns_409(client):
    add_event(client, event_code="CON-001")

    response = client.post("/api/events", json=valid_payload(event_code="con-001"))

    assert response.status_code == 409
    assert "CON-001" in response.json()["detail"]
    assert codes(client.get("/api/events")) == ["CON-001"]


@pytest.mark.parametrize(
    "overrides",
    [
        {"name": "   "},
        {"category": "festival"},
        {"date_time": in_days(-1)},
        {"ticket_price": "-1.00"},
        {"available_seats": -1},
        {"id": 5},
    ],
    ids=["blank-name", "bad-category", "past-date", "bad-price", "bad-seats", "id"],
)
def test_add_invalid_event_returns_422_and_saves_nothing(client, overrides):
    response = client.post("/api/events", json=valid_payload(**overrides))

    assert response.status_code == 422
    assert client.get("/api/events").json() == []


# --- GET /api/events ---


def test_list_is_empty_when_there_are_no_events(client):
    response = client.get("/api/events")

    assert response.status_code == 200
    assert response.json() == []


def test_list_shows_only_upcoming_events_soonest_first(client, db):
    add_past_event(db, event_code="PAST")
    add_event(client, event_code="LATER", date_time=in_days(20))
    add_event(client, event_code="SOONER", date_time=in_days(10))

    assert codes(client.get("/api/events")) == ["SOONER", "LATER"]


# --- GET /api/events/search ---


@pytest.fixture
def catalogue(client, db):
    """Three upcoming events that differ in every searchable field, plus a past one."""
    add_event(
        client,
        event_code="MUSIC",
        name="Winter Music Night",
        venue="City Hall",
        category="concert",
        date_time=in_days(10),
        ticket_price="500.00",
    )
    add_event(
        client,
        event_code="TECH",
        name="Tech Summit",
        venue="Convention Centre",
        category="conference",
        date_time=in_days(20),
        ticket_price="1500.00",
    )
    add_event(
        client,
        event_code="FOOTY",
        name="Football Final",
        venue="City Stadium",
        category="sports",
        date_time=in_days(30),
        ticket_price="900.00",
    )
    add_past_event(db, event_code="OLD", name="Old Music Night")


@pytest.mark.parametrize(
    "params, expected",
    [
        ({}, ["MUSIC", "TECH", "FOOTY"]),
        ({"name": "music"}, ["MUSIC"]),
        ({"venue": "CITY"}, ["MUSIC", "FOOTY"]),
        ({"category": "conference"}, ["TECH"]),
        ({"date_from": in_days(20)}, ["TECH", "FOOTY"]),
        ({"date_to": in_days(20)}, ["MUSIC", "TECH"]),
        ({"date_from": in_days(15), "date_to": in_days(25)}, ["TECH"]),
        ({"min_price": "900"}, ["TECH", "FOOTY"]),
        ({"max_price": "900"}, ["MUSIC", "FOOTY"]),
        ({"min_price": "600", "max_price": "1000"}, ["FOOTY"]),
        ({"venue": "city", "category": "sports"}, ["FOOTY"]),
        ({"name": "opera"}, []),
        ({"date_from": in_days(-10)}, ["MUSIC", "TECH", "FOOTY"]),
        # "%" and "_" are wildcards in SQL, but plain text to the person searching.
        ({"name": "%"}, []),
        ({"name": "_"}, []),
    ],
    ids=[
        "no-filters",
        "name-part-any-case",
        "venue-part-any-case",
        "category",
        "from-date-inclusive",
        "to-date-inclusive",
        "date-range",
        "min-price-inclusive",
        "max-price-inclusive",
        "price-range",
        "filters-combine",
        "no-match",
        "never-past-events",
        "percent-is-plain-text",
        "underscore-is-plain-text",
    ],
)
# catalogue fixture creates 3 upcoming events and one past event
def test_search(client, catalogue, params, expected):
    response = client.get("/api/events/search", params=params)

    assert codes(response) == expected


@pytest.mark.parametrize(
    "params",
    [
        {"category": "festival"},
        {"date_from": "2027-03-15T18:30:00"},
        {"min_price": "-1"},
        {"max_price": "cheap"},
        {"min_price": "1000", "max_price": "500"},
        {"date_from": in_days(20), "date_to": in_days(10)},
    ],
    ids=[
        "bad-category",
        "date-without-time-zone",
        "negative-price",
        "price-not-a-number",
        "price-range-backwards",
        "date-range-backwards",
    ],
)
def test_search_with_invalid_filters_returns_422(client, params):
    response = client.get("/api/events/search", params=params)

    assert response.status_code == 422


# --- PUT /api/events/{id} ---


def test_update_event_returns_200_and_the_new_details(client):
    event = add_event(client)

    response = client.put(
        f"/api/events/{event['id']}",
        json=valid_payload(name="Jazz Evening", available_seats=50),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["id"] == event["id"]
    assert body["name"] == "Jazz Evening"
    assert body["available_seats"] == 50
    # The list shows the change, so it was saved.
    assert client.get("/api/events").json() == [body]


def test_update_event_can_move_it_into_the_past(client):
    # plan.md §5: the future-date rule applies only when adding an event.
    event = add_event(client)

    response = client.put(
        f"/api/events/{event['id']}", json=valid_payload(date_time=in_days(-1))
    )

    assert response.status_code == 200
    assert client.get("/api/events").json() == []


def test_update_missing_event_returns_404_and_creates_nothing(client):
    response = client.put("/api/events/999", json=valid_payload())

    assert response.status_code == 404
    # A route that does not exist also gives 404, so check the message too.
    assert response.json()["detail"] == "Event not found"
    assert client.get("/api/events").json() == []


def test_update_to_another_events_code_returns_409(client):
    add_event(client, event_code="CON-001")
    second = add_event(client, event_code="CON-002")

    response = client.put(
        f"/api/events/{second['id']}", json=valid_payload(event_code="con-001")
    )

    assert response.status_code == 409
    assert "CON-001" in response.json()["detail"]
    assert sorted(codes(client.get("/api/events"))) == ["CON-001", "CON-002"]


@pytest.mark.parametrize(
    "payload",
    [
        valid_payload(name="   "),
        valid_payload(category="festival"),
        valid_payload(ticket_price="-1.00"),
        valid_payload(id=5),
        {"name": "Jazz Evening"},
    ],
    ids=["blank-name", "bad-category", "bad-price", "id", "only-some-fields"],
)
def test_invalid_update_returns_422_and_changes_nothing(client, payload):
    event = add_event(client)

    response = client.put(f"/api/events/{event['id']}", json=payload)

    assert response.status_code == 422
    assert client.get("/api/events").json() == [event]


# --- DELETE /api/events/{id} ---


def test_delete_event_returns_204_and_removes_only_that_event(client):
    add_event(client, event_code="KEEP")
    remove = add_event(client, event_code="REMOVE")

    response = client.delete(f"/api/events/{remove['id']}")

    assert response.status_code == 204
    assert response.content == b""
    assert codes(client.get("/api/events")) == ["KEEP"]


def test_delete_missing_event_returns_404(client):
    response = client.delete("/api/events/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_deleting_the_same_event_twice_returns_404(client):
    event = add_event(client)
    client.delete(f"/api/events/{event['id']}")

    response = client.delete(f"/api/events/{event['id']}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_delete_with_an_id_that_is_not_a_number_returns_422(client):
    response = client.delete("/api/events/abc")

    assert response.status_code == 422


# --- Very large numbers ---

# Too big for a database integer, which stops at 2**63 - 1.
HUGE = 2**70


def test_add_event_with_huge_seat_count_returns_422(client):
    response = client.post("/api/events", json=valid_payload(available_seats=HUGE))

    assert response.status_code == 422
    assert client.get("/api/events").json() == []


def test_update_with_huge_seat_count_returns_422(client):
    event = add_event(client)

    response = client.put(
        f"/api/events/{event['id']}", json=valid_payload(available_seats=HUGE)
    )

    assert response.status_code == 422
    assert client.get("/api/events").json() == [event]


def test_update_with_huge_id_returns_422(client):
    response = client.put(f"/api/events/{HUGE}", json=valid_payload())

    assert response.status_code == 422


def test_delete_with_huge_id_returns_422(client):
    response = client.delete(f"/api/events/{HUGE}")

    assert response.status_code == 422



def test_update_with_huge_negative_id_returns_422(client):
    response = client.put(f"/api/events/{-HUGE}", json=valid_payload())

    assert response.status_code == 422


def test_delete_with_huge_negative_id_returns_422(client):
    response = client.delete(f"/api/events/{-HUGE}")

    assert response.status_code == 422
