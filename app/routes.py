from collections.abc import Iterator, Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from . import service
from .database import Booking
from .schemas import BookingCreate, BookingOut

router = APIRouter(prefix="/bookings", tags=["Bookings"])


def get_session(request: Request) -> Iterator[Session]:
    with Session(request.app.state.engine, expire_on_commit=False) as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


@router.post("", response_model=BookingOut, status_code=status.HTTP_201_CREATED)
def create_booking(data: BookingCreate, session: SessionDep) -> Booking:
    booking = service.create_booking(session, data)
    if booking is None:
        raise HTTPException(status.HTTP_409_CONFLICT, "Slot is already booked")
    return booking


@router.get("", response_model=list[BookingOut])
def list_bookings(session: SessionDep) -> Sequence[Booking]:
    return service.list_bookings(session)
