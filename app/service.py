import sqlite3
from collections.abc import Sequence
from datetime import date

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .database import Booking
from .schemas import BookingCreate


def create_booking(session: Session, data: BookingCreate) -> Booking | None:
    """Return None if an active booking already occupies this slot."""
    booking = Booking(**data.model_dump())
    session.add(booking)
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        if error.orig.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            return None
        raise
    return booking


def list_bookings(session: Session, booking_date: date | None) -> Sequence[Booking]:
    query = select(Booking).order_by(Booking.id)
    if booking_date is not None:
        query = query.where(Booking.booking_date == booking_date)
    return session.scalars(query).all()


def get_booking(session: Session, booking_id: int) -> Booking | None:
    # Generated IDs start at 1 and SQLite can only bind signed 64-bit integers.
    if not 1 <= booking_id <= 2**63 - 1:
        return None
    return session.get(Booking, booking_id)


def cancel_booking(session: Session, booking: Booking) -> Booking:
    booking.status = "cancelled"
    session.commit()
    return booking
