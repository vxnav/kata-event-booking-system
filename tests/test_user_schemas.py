"""Tests for the validation of user details."""

import pytest
from pydantic import ValidationError

from app.schemas import UserBase


def user_data(**overrides):
    """Valid user details. Pass any field to replace its default value."""
    fields = {"username": "asha", "email": "asha@example.com"}
    fields.update(overrides)
    return fields


def test_valid_details_are_accepted():
    user = UserBase(**user_data())

    assert (user.username, user.email) == ("asha", "asha@example.com")


def test_email_is_saved_in_lower_case():
    user = UserBase(**user_data(email="Asha@Example.COM"))

    assert user.email == "asha@example.com"


@pytest.mark.parametrize(
    "email",
    ["", "asha", "asha@", "@example.com", "asha@example", "a sha@example.com"],
    ids=["empty", "no-at", "no-domain", "no-name", "no-dot", "space"],
)
def test_invalid_email_is_rejected(email):
    with pytest.raises(ValidationError):
        UserBase(**user_data(email=email))


@pytest.mark.parametrize(
    "username",
    ["ab", "a" * 31, "asha rao", "asha@home"],
    ids=["too-short", "too-long", "space", "symbol"],
)
def test_invalid_username_is_rejected(username):
    with pytest.raises(ValidationError):
        UserBase(**user_data(username=username))


def test_unknown_field_is_rejected():
    # Stops anyone making themselves an admin by sending "role"
    with pytest.raises(ValidationError):
        UserBase(**user_data(role="admin"))
