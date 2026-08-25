from fastapi import APIRouter, HTTPException, status, Depends
from bson import ObjectId
from pymongo import ReturnDocument
from typing import List, Optional

from app.database import get_database
from app.models import (
    EventResponse,
    BookingRequest,
    BookingResponse,
    BookingStatus,
    SeatStatus
)
from app.auth import get_current_user


router = APIRouter(prefix="/api", tags=["Bookings & Events"])


def format_doc(doc):
    doc["id"] = str(doc["_id"])
    del doc["_id"]
    return doc


# ============================================================
# PUBLIC EVENT ENDPOINTS
# ============================================================

@router.get("/events", response_model=List[EventResponse])
async def list_events():
    db = get_database()
    cursor = db.events.find({})

    events = []

    async for doc in cursor:
        events.append(format_doc(doc))

    return events


@router.get("/events/{event_id}", response_model=EventResponse)
async def get_event(event_id: str):
    db = get_database()

    if not ObjectId.is_valid(event_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid Event ID format"
        )

    event = await db.events.find_one(
        {"_id": ObjectId(event_id)}
    )

    if not event:
        raise HTTPException(
            status_code=404,
            detail="Event not found"
        )

    return format_doc(event)


# ============================================================
# PROTECTED BOOKING ENDPOINT
# ============================================================

@router.post(
    "/bookings",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_booking(
    payload: BookingRequest,
    current_user: dict = Depends(get_current_user)
):
    db = get_database()

    if not ObjectId.is_valid(payload.event_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid Event ID format"
        )

    if not payload.seat_ids:
        raise HTTPException(
            status_code=400,
            detail="Must select at least one seat"
        )

    # ATOMIC CONCURRENCY ENGINE
    # Every requested seat must still be available.
    updated_event = await db.events.find_one_and_update(
        {
            "_id": ObjectId(payload.event_id),
            "seats": {
                "$all": [
                    {
                        "$elemMatch": {
                            "seat_id": sid,
                            "status": SeatStatus.AVAILABLE.value
                        }
                    }
                    for sid in payload.seat_ids
                ]
            }
        },
        {
            "$set": {
                "seats.$[elem].status": SeatStatus.BOOKED.value
            }
        },
        array_filters=[
            {
                "elem.seat_id": {
                    "$in": payload.seat_ids
                }
            }
        ],
        return_document=ReturnDocument.AFTER
    )

    if not updated_event:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Seat no longer available. One or more selected seats have already been booked."
        )

    # User identity comes from the verified JWT session.
    # Do not trust user_name/user_email from the frontend.
    booking_doc = {
        "event_id": payload.event_id,
        "seat_ids": payload.seat_ids,
        "user_name": current_user["name"],
        "user_email": current_user["email"].lower(),
        "status": BookingStatus.CONFIRMED.value
    }

    result = await db.bookings.insert_one(booking_doc)

    booking_doc["id"] = str(result.inserted_id)
    del booking_doc["_id"]

    return booking_doc


# ============================================================
# PROTECTED: GET USER BOOKINGS
# ============================================================

@router.get(
    "/bookings",
    response_model=List[BookingResponse]
)
async def get_user_bookings(
    current_user: dict = Depends(get_current_user)
):
    db = get_database()

    # Only return bookings belonging to authenticated user.
    cursor = db.bookings.find(
        {
            "user_email": current_user["email"].lower()
        }
    )

    bookings = []

    async for doc in cursor:
        bookings.append(format_doc(doc))

    return bookings


# ============================================================
# PROTECTED: CANCEL BOOKING
# ============================================================

@router.post(
    "/bookings/{booking_id}/cancel",
    response_model=BookingResponse
)
async def cancel_booking(
    booking_id: str,
    current_user: dict = Depends(get_current_user)
):
    db = get_database()

    if not ObjectId.is_valid(booking_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid Booking ID format"
        )

    booking = await db.bookings.find_one(
        {"_id": ObjectId(booking_id)}
    )

    if not booking:
        raise HTTPException(
            status_code=404,
            detail="Booking not found"
        )

    # User can only cancel their own booking.
    if booking["user_email"] != current_user["email"].lower():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to cancel this booking."
        )

    if booking["status"] == BookingStatus.CANCELLED.value:
        raise HTTPException(
            status_code=400,
            detail="Booking is already cancelled"
        )

    # Revert seats back to available atomically.
    await db.events.update_one(
        {
            "_id": ObjectId(booking["event_id"])
        },
        {
            "$set": {
                "seats.$[elem].status": SeatStatus.AVAILABLE.value
            }
        },
        array_filters=[
            {
                "elem.seat_id": {
                    "$in": booking["seat_ids"]
                }
            }
        ]
    )

    # Update booking status.
    updated_booking = await db.bookings.find_one_and_update(
        {
            "_id": ObjectId(booking_id)
        },
        {
            "$set": {
                "status": BookingStatus.CANCELLED.value
            }
        },
        return_document=ReturnDocument.AFTER
    )

    return format_doc(updated_booking)