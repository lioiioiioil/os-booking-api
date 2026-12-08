from collections.abc import Iterator, Sequence
from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from . import service
from .database import Booking
from .schemas import BookingCreate, BookingOut

router = APIRouter(prefix="/bookings", tags=["Bookings"])


def get_session(request: Request) -> Iterator[Session]:
    with Session(request.app.state.engine, expire_on_commit=False) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


def existing_booking(id: int, session: SessionDep) -> Booking:
    booking = service.get_booking(session, id)
    if booking is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    return booking


ExistingBooking = Annotated[Booking, Depends(existing_booking)]


@router.post("", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(data: BookingCreate, session: SessionDep) -> Booking:
    booking = service.create_booking(session, data)
    if booking is None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Slot is already booked")
    return booking


@router.get("", response_model=list[BookingOut])
def list_bookings(
    session: SessionDep,
    booking_date: Annotated[date | None, Query(alias="date")] = None,
) -> Sequence[Booking]:
    return service.list_bookings(session, booking_date)


@router.get("/{id}", response_model=BookingOut)
def get_booking(booking: ExistingBooking) -> Booking:
    return booking


@router.delete("/{id}", response_model=BookingOut)
def cancel_booking(booking: ExistingBooking, session: SessionDep) -> Booking:
    return service.cancel_booking(session, booking)
