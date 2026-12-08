import re
from datetime import date, time, timedelta
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator


WHOLE_HOUR = re.compile(r"[0-9]{2}:00(:00([.,]0+)?)?")


class BookingFields(BaseModel):
    name: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=2, max_length=50)
    ]
    phone: str = Field(pattern=r"^\+7[0-9]{10}$")
    booking_date: date
    booking_time: time
    guests: int = Field(strict=True, ge=1, le=10)


class BookingCreate(BookingFields):
    @field_validator("booking_date")
    @classmethod
    def check_booking_date(cls, value: date) -> date:
        today = date.today()
        if not today <= value <= today + timedelta(days=30):
            raise ValueError("Booking date must be between today and 30 days from today")
        return value

    @field_validator("booking_time", mode="before")
    @classmethod
    def check_booking_time(cls, value: object) -> time:
        if isinstance(value, time):
            value = value.isoformat()
        # Inspect the input before time parsing can truncate fractional seconds.
        if not isinstance(value, str) or not WHOLE_HOUR.fullmatch(value):
            raise ValueError("Booking time must be a whole local hour")
        hour = int(value[:2])
        if not 12 <= hour <= 22:
            raise ValueError("Booking time must be between 12:00 and 22:00")
        return time(hour)


class BookingOut(BookingFields):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: Literal["active", "cancelled"]
