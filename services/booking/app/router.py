from fastapi import APIRouter, Header, HTTPException, status
from bson import ObjectId
from datetime import datetime, timezone

from app.database import events_collection, bookings_collection
from app.models import SeatReservation, EventCreate


router = APIRouter(
    prefix="/api/v1/bookings",
    tags=["Booking Microservice"]
)


# ---------------------------------------------------------
# Trusted Identity
# ---------------------------------------------------------

def get_authenticated_user(
    x_user_id: str = Header(..., alias="X-User-Id"),
    x_user_email: str = Header(..., alias="X-User-Email")
):
    if not x_user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing required identity headers from Gateway"
        )

    return {
        "user_id": x_user_id,
        "email": x_user_email
    }


# ---------------------------------------------------------
# Create Event
# ---------------------------------------------------------

@router.post(
    "/events",
    status_code=status.HTTP_201_CREATED
)
async def create_event(event: EventCreate):
    """
    Create a theatre event with 50 seats.

    Layout:

    A1 A2 A3 A4 A5
    B1 B2 B3 B4 B5
    C1 C2 C3 C4 C5
    D1 D2 D3 D4 D5
    E1 E2 E3 E4 E5
    F1 F2 F3 F4 F5
    G1 G2 G3 G4 G5
    H1 H2 H3 H4 H5
    I1 I2 I3 I4 I5
    J1 J2 J3 J4 J5

    Total: 50 seats
    """

    rows = 10
    seats_per_row = 5

    seats = []

    for row_index in range(rows):
        row_letter = chr(ord("A") + row_index)

        for seat_number in range(1, seats_per_row + 1):
            seats.append({
                "seat_number": f"{row_letter}{seat_number}",
                "is_booked": False,
                "booked_by_user_id": None
            })

    total_seats = len(seats)

    doc = {
        "title": event.title,
        "total_seats": total_seats,
        "available_seats": total_seats,
        "seats": seats
    }

    result = await events_collection.insert_one(doc)

    return {
        "event_id": str(result.inserted_id),
        "title": event.title,
        "total_seats": total_seats
    }


# ---------------------------------------------------------
# Get Events
# ---------------------------------------------------------

@router.get("/events")
async def get_events():
    """
    Return all events.
    """

    events = []

    async for event in events_collection.find():

        events.append({
            "id": str(event["_id"]),
            "event_id": str(event["_id"]),
            "title": event.get("title", ""),
            "total_seats": event.get("total_seats", 0),
            "available_seats": event.get("available_seats", 0),
            "seats": event.get("seats", [])
        })

    return events


# ---------------------------------------------------------
# Get Single Event
# ---------------------------------------------------------

@router.get("/events/{event_id}")
async def get_event(event_id: str):
    """
    Return a single event by ID.
    """

    try:
        event_obj_id = ObjectId(event_id)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid event_id format"
        )

    event = await events_collection.find_one(
        {"_id": event_obj_id}
    )

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return {
        "id": str(event["_id"]),
        "event_id": str(event["_id"]),
        "title": event.get("title", ""),
        "total_seats": event.get("total_seats", 0),
        "available_seats": event.get("available_seats", 0),
        "seats": event.get("seats", [])
    }


# ---------------------------------------------------------
# Reserve Seat
# ---------------------------------------------------------

@router.post("")
async def reserve_seat(
    reservation: SeatReservation,
    x_user_id: str = Header(..., alias="X-User-Id"),
    x_user_email: str = Header(..., alias="X-User-Email")
):
    """
    Reserve a seat.

    Uses MongoDB atomic find_one_and_update
    to prevent double booking.
    """

    user_id = x_user_id

    try:
        event_obj_id = ObjectId(reservation.event_id)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid event_id format"
        )

    updated_event = await events_collection.find_one_and_update(
        {
            "_id": event_obj_id,
            "seats": {
                "$elemMatch": {
                    "seat_number": reservation.seat_number,
                    "is_booked": False
                }
            }
        },
        {
            "$set": {
                "seats.$.is_booked": True,
                "seats.$.booked_by_user_id": user_id
            },
            "$inc": {
                "available_seats": -1
            }
        },
        return_document=True
    )

    if not updated_event:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Seat already reserved or invalid event/seat configuration"
        )

    booking_doc = {
        "event_id": reservation.event_id,
        "seat_number": reservation.seat_number,
        "user_id": user_id,
        "user_email": x_user_email,
        "booked_at": datetime.now(timezone.utc)
    }

    result = await bookings_collection.insert_one(booking_doc)

    return {
        "id": str(result.inserted_id),
        "message": "Seat successfully reserved",
        "event_id": reservation.event_id,
        "seat_number": reservation.seat_number,
        "user_id": user_id,
        "user_email": x_user_email
    }


# ---------------------------------------------------------
# Get Current User Bookings
# ---------------------------------------------------------

@router.get("/user")
async def get_user_bookings(
    x_user_id: str = Header(..., alias="X-User-Id")
):
    """
    Return bookings belonging to the authenticated user.
    """

    bookings = []

    cursor = bookings_collection.find({
        "user_id": x_user_id
    })

    async for booking in cursor:

        bookings.append({
            "id": str(booking["_id"]),
            "event_id": booking["event_id"],
            "seat_number": booking["seat_number"],
            "user_id": booking["user_id"],
            "user_email": booking.get("user_email", ""),
            "booked_at": booking.get("booked_at")
        })

    return bookings


# ---------------------------------------------------------
# Cancel Reservation
# ---------------------------------------------------------

@router.post("/{event_id}/cancel/{seat_number}")
async def cancel_reservation(
    event_id: str,
    seat_number: str,
    x_user_id: str = Header(..., alias="X-User-Id"),
    x_user_email: str = Header(..., alias="X-User-Email")
):
    """
    Cancel a seat reservation.

    Only the user who owns the reservation can cancel it.
    """

    try:
        event_obj_id = ObjectId(event_id)
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid event_id format"
        )

    updated_event = await events_collection.find_one_and_update(
        {
            "_id": event_obj_id,
            "seats": {
                "$elemMatch": {
                    "seat_number": seat_number,
                    "is_booked": True,
                    "booked_by_user_id": x_user_id
                }
            }
        },
        {
            "$set": {
                "seats.$.is_booked": False,
                "seats.$.booked_by_user_id": None
            },
            "$inc": {
                "available_seats": 1
            }
        },
        return_document=True
    )

    if not updated_event:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=(
                "Cannot cancel booking: Seat not found, "
                "not booked, or owned by another user"
            )
        )

    await bookings_collection.delete_one({
        "event_id": event_id,
        "seat_number": seat_number,
        "user_id": x_user_id
    })

    return {
        "message": "Reservation successfully cancelled",
        "event_id": event_id,
        "seat_number": seat_number
    }