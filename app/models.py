from datetime import datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, DateTime, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Event(Base):
    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    event_code: Mapped[str] = mapped_column(String(20), unique=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    venue: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(20))
    date_time: Mapped[datetime] = mapped_column(DateTime)
    ticket_price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    available_seats: Mapped[int] = mapped_column()

    __table_args__ = (
        # Non-negative prices and seats
        CheckConstraint("ticket_price >= 0", name="check_price_positive"),
        CheckConstraint("available_seats >= 0", name="check_seats_positive"),
        # Disallow empty titles
        CheckConstraint("trim(name) != ''", name="check_name_not_empty"),
        CheckConstraint("trim(venue) != ''", name="check_venue_not_empty")
    )