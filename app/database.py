from datetime import date, time

from sqlalchemy import Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Booking(Base):
    __tablename__ = "bookings"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    phone: Mapped[str]
    booking_date: Mapped[date]
    booking_time: Mapped[time]
    guests: Mapped[int]
    status: Mapped[str] = mapped_column(default="active")


# Cancelled bookings stay in the table but release their slot.
# https://docs.sqlalchemy.org/en/20/dialects/sqlite.html#partial-indexes
Index(
    "uq_active_booking_slot",
    Booking.booking_date,
    Booking.booking_time,
    unique=True,
    sqlite_where=Booking.status == "active",
)
