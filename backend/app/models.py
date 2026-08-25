from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
from enum import Enum

class SeatStatus(str, Enum):
    AVAILABLE = "available"
    BOOKED = "booked"

class SeatCategory(str, Enum):
    STANDARD = "Standard"
    PREMIUM = "Premium"

class Seat(BaseModel):
    seat_id: str  # e.g., "A1", "B5"
    row: str      # e.g., "A"
    number: int   # e.g., 1
    status: SeatStatus = SeatStatus.AVAILABLE
    category: SeatCategory = SeatCategory.STANDARD
    price: float = 100.0

class EventBase(BaseModel):
    title: str
    datetime: str
    venue: str

class EventCreate(EventBase):
    rows: int = 5
    seats_per_row: int = 10

class EventResponse(EventBase):
    id: str
    seats: List[Seat]

class BookingRequest(BaseModel):
    event_id: str
    seat_ids: List[str]
    user_name: str
    user_email: EmailStr

class BookingStatus(str, Enum):
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"

class BookingResponse(BaseModel):
    id: str
    event_id: str
    seat_ids: List[str]
    user_name: str
    user_email: str
    status: BookingStatus

class UserSignupModel(BaseModel):
    name: str
    email: EmailStr
    password: str


class UserLoginModel(BaseModel):
    email: EmailStr
    password: str


class UserResponseModel(BaseModel):
    id: str
    name: str
    email: EmailStr