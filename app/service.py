import sqlite3
from collections.abc import Sequence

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


def list_bookings(session: Session) -> Sequence[Booking]:
    return session.scalars(select(Booking).order_by(Booking.id)).all()
