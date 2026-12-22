"""Tests for the User table."""

from datetime import datetime, timezone

import pytest
from sqlalchemy.exc import IntegrityError

from app.models import User


def make_user(**overrides):
    """Build a valid User. Pass any field to replace its default value."""
    fields = {
        "username": "asha",
        "email": "asha@example.com",
        "hashed_password": "not-a-real-hash",
    }
    fields.update(overrides)
    return User(**fields)


def test_user_can_be_saved_and_gets_an_id(db):
    user = make_user()

    db.add(user)
    db.commit()

    assert isinstance(user.id, int)


def test_role_defaults_to_user(db):
    user = make_user()

    db.add(user)
    db.commit()

    assert user.role == "user"


def test_role_can_be_admin(db):
    user = make_user(role="admin")

    db.add(user)
    db.commit()

    assert user.role == "admin"


def test_registered_at_is_set_to_the_current_utc_time(db):
    before = datetime.now(timezone.utc)
    user = make_user()

    db.add(user)
    db.commit()

    assert before <= user.registered_at <= datetime.now(timezone.utc)


@pytest.mark.parametrize(
    "field, bad_value",
    [
        ("role", "manager"),
        ("role", "Admin"),
        ("username", "   "),
        ("email", ""),
        ("hashed_password", ""),
    ],
    ids=["unknown-role", "capital-role", "blank-username", "empty-email", "empty-hash"],
)
def test_database_rejects_invalid_user_field(db, field, bad_value):
    db.add(make_user(**{field: bad_value}))

    with pytest.raises(IntegrityError):
        db.commit()


@pytest.mark.parametrize(
    "duplicate",
    [
        {"username": "ASHA", "email": "other@example.com"},
        {"username": "other", "email": "ASHA@example.com"},
    ],
    ids=["same-username", "same-email"],
)
def test_username_and_email_are_unique_ignoring_case(db, duplicate):
    db.add(make_user())
    db.commit()

    db.add(make_user(**duplicate))

    with pytest.raises(IntegrityError):
        db.commit()
