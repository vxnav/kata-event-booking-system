from datetime import datetime, timezone
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, Numeric, String
from sqlalchemy.types import TypeDecorator
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


# custom column type
# wraps SQLAlchemy's normal DateTime and adds two conversion steps:
# 1. Python -> Database: time to UTC (18:30 + 5:30 = 13:00 UTC) then removes the tz label as SQLite can't store it
# 2. Database -> Python: stored value is UTC so put the UTC label back
class UTCDateTime(TypeDecorator):
    """Store datetimes as UTC and return them with the UTC time zone attached.

    SQLite has no time zone type and drops the offset, so we convert to UTC
    before saving and label the value as UTC when loading it back.
    """

    # tells SQLAlchemy that underneath, this is a normal DateTime column
    impl = DateTime
    # safe to cache (will give warning otherwise)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        # Python -> database: convert to UTC, then drop the label SQLite can't keep.
        if value is None:
            return None
        return value.astimezone(timezone.utc).replace(tzinfo=None)

    def process_result_value(self, value, dialect):
        # Database -> Python: the stored value is UTC, so label it as UTC.
        if value is None:
            return None
        return value.replace(tzinfo=timezone.utc)


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    # NOCASE makes SQLite ignore upper/lower case when comparing codes
    event_code: Mapped[str] = mapped_column(
        String(20, collation="NOCASE"), unique=True
    )
    name: Mapped[str] = mapped_column(String(200))
    venue: Mapped[str] = mapped_column(String(200))
    category: Mapped[str] = mapped_column(String(20))
    date_time: Mapped[datetime] = mapped_column(UTCDateTime, index=True)
    ticket_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    available_seats: Mapped[int] = mapped_column()

    __table_args__ = (
        # Non-negative prices and seats
        CheckConstraint("ticket_price >= 0", name="check_price_positive"),
        CheckConstraint("available_seats >= 0", name="check_seats_positive"),
        # Disallow empty titles
        CheckConstraint("trim(name) != ''", name="check_name_not_empty"),
        CheckConstraint("trim(venue) != ''", name="check_venue_not_empty"),
        # Disallow use of deleted ids
        {"sqlite_autoincrement": True},
    )


class User(Base):
    """An account used to log in. The role decides what it is allowed to do."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(
        String(30, collation="NOCASE"), unique=True
    )
    # 254 is the longest a usable email address can be
    email: Mapped[str] = mapped_column(String(254, collation="NOCASE"), unique=True)
    # Only the hash is stored, never the password itself
    hashed_password: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(10), default="user", server_default="user")
    # A function, not a value, so the time is taken when each user is saved
    registered_at: Mapped[datetime] = mapped_column(
        UTCDateTime, default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        CheckConstraint("role IN ('admin', 'user')", name="check_role_valid"),
        CheckConstraint("trim(username) != ''", name="check_username_not_empty"),
        CheckConstraint("trim(email) != ''", name="check_email_not_empty"),
        CheckConstraint("hashed_password != ''", name="check_password_hash_not_empty"),
        # A deleted user's id is never given to someone else
        {"sqlite_autoincrement": True},
    )
