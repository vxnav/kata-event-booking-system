from datetime import datetime, timezone
from decimal import Decimal
from typing import Annotated, Literal

# AwareDateTime requires a time zone
# ConfigDict sets the rules for a whole schema
# Field adds number rules
# StringConstraints is a set of rule for texts
# field_serializer controls how a field is turned into output
# field_validator lets us write our own checks 
from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    field_serializer,
    field_validator,
    model_validator,
)

# creating event_code as a type of its own
# 3 to 20 characters: letters, numbers and hyphens only, saved in capitals.
EventCode = Annotated[
    str,
    StringConstraints(
        to_upper=True,
        min_length=3,
        max_length=20,
        pattern=r"^[A-Za-z0-9-]+$",
    ),
]

# 1 to 200 characters after removing spaces at the start and end.
Text = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=200),
]

# defines valid categories
Category = Literal["concert", "conference", "sports", "theatre"]

# The most that the price column, Numeric(10, 2), is designed to hold.
MAX_TICKET_PRICE = Decimal("99999999.99")
MAX_SEATS = 1_000_000


class EventBase(BaseModel):
    """Fields and rules shared by every event schema."""

    # Reject any field not listed below, including "id".
    # otherwise Pydantic quietly drops unknown fields
    model_config = ConfigDict(extra="forbid")

    event_code: EventCode
    name: Text
    venue: Text
    category: Category
    date_time: AwareDatetime
    ticket_price: Annotated[Decimal, Field(ge=0, le=MAX_TICKET_PRICE, decimal_places=2)]
    available_seats: Annotated[int, Field(ge=0, le=MAX_SEATS)]


class EventCreate(EventBase):
    """Body for adding an event (POST)."""

    # run this function check the date_time field
    # runs after the built-in checks
    @field_validator("date_time")
    # required in Pydantic for validators
    # tells Python that the func belongs to the class itself not the event object
    @classmethod
    # first input = cls not self -> tells us its a class value
    def date_time_must_be_in_the_future(cls, value: datetime) -> datetime:
        if value <= datetime.now(timezone.utc):
            raise ValueError("date_time must be in the future")
        return value


class EventUpdate(EventBase):
    """Body for updating an event (PUT). Every field is required."""


class EventResponse(EventBase):
    """What the API sends back."""

    # allow building this schema from a database Event object
    # eg, from event.id, event.name
    model_config = ConfigDict(from_attributes=True)

    id: int

    # use this function whenever ticket_price is turned into output
    # validator -> checks data coming in
    # serializer -> shapes data going out
    @field_serializer("ticket_price")
    # self -> works on a single response object, no need of @classmethod
    def price_as_text(self, value: Decimal) -> str:
        # Always two decimal places, sent as text to keep it exact: "499.00".
        return f"{value:.2f}"


class EventSearch(BaseModel):
    """Query parameters for searching events. Every filter is optional."""

    name: str | None = None
    venue: str | None = None
    category: Category | None = None
    date_from: AwareDatetime | None = None
    date_to: AwareDatetime | None = None
    min_price: Annotated[Decimal | None, Field(ge=0)] = None
    max_price: Annotated[Decimal | None, Field(ge=0)] = None

    # runs after every field has been checked, so two fields can be compared
    @model_validator(mode="after")
    def ranges_must_not_be_backwards(self):
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValueError("date_from must not be after date_to")
        # "is not None" because a price of 0 counts as False in Python
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("min_price must not be above max_price")
        return self


# 3 to 30 characters: letters, numbers and underscores only.
Username = Annotated[
    str,
    StringConstraints(min_length=3, max_length=30, pattern=r"^[A-Za-z0-9_]+$"),
]


class UserBase(BaseModel):
    """User details that a client is allowed to send."""

    # "role" is not listed, so nobody can make themselves an admin
    model_config = ConfigDict(extra="forbid")

    username: Username
    # EmailStr checks that the text has the shape of an email address
    email: EmailStr

    # runs after EmailStr has accepted the address
    @field_validator("email")
    @classmethod
    def email_in_lower_case(cls, value: str) -> str:
        return value.lower()
