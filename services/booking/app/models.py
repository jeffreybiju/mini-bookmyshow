from pydantic import BaseModel, Field
from typing import List, Optional

class SeatReservation(BaseModel):
    event_id: str
    seat_number: str

class EventCreate(BaseModel):
    title: str
    total_seats: int

class Seat(BaseModel):
    seat_number: str
    is_booked: bool = False
    booked_by_user_id: Optional[str] = None