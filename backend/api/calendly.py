import json
from pathlib import Path
from fastapi import APIRouter, HTTPException, Query
from typing import List
from datetime import datetime, timedelta
import uuid

from backend.models.schemas import (
    AvailabilityResponse, 
    Slot,
    BookingRequest,
    BookingResponse,
    BookingDetails
)
from backend.utils.time_utils import (
    parse_time,
    generate_slots,
    time_overlap,
)

router = APIRouter()

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

APPOINTMENT_TYPES = {
    "consultation": 30,
    "followup": 15,
    "physical": 45,
    "specialist": 60,
}


def load_schedule():
    with open(DATA_DIR / "doctor_schedule.json", "r") as f:
        return json.load(f)


def load_appointments():
    with open(DATA_DIR / "appointments.json", "r") as f:
        return json.load(f)


@router.get("/availability", response_model=AvailabilityResponse)
def get_availability(
    date: str = Query(..., example="2024-01-15"),
    appointment_type: str = Query(..., example="consultation"),
):
    if appointment_type not in APPOINTMENT_TYPES:
        raise HTTPException(status_code=400, detail="Invalid appointment type")

    duration = APPOINTMENT_TYPES[appointment_type]
    schedule = load_schedule()
    appointments = load_appointments()

    working_start = schedule["working_hours"]["start"]
    working_end = schedule["working_hours"]["end"]

    slots = generate_slots(working_start, working_end, duration)

    response_slots: List[Slot] = []

    for start, end in slots:
        is_available = True

        for appt in appointments:
            if appt["date"] != date:
                continue

            booked_start = parse_time(appt["start_time"])
            booked_end = parse_time(appt["end_time"])

            if time_overlap(
                parse_time(start),
                parse_time(end),
                booked_start,
                booked_end,
            ):
                is_available = False
                break

        response_slots.append(
            Slot(
                start_time=start,
                end_time=end,
                available=is_available,
            )
        )

    return AvailabilityResponse(
        date=date,
        available_slots=response_slots,
    )


@router.post("/book", response_model=BookingResponse)
def book_appointment(payload: BookingRequest):
    if payload.appointment_type not in APPOINTMENT_TYPES:
        raise HTTPException(status_code=400, detail="Invalid appointment type")

    duration = APPOINTMENT_TYPES[payload.appointment_type]

    schedule = load_schedule()
    working_start = parse_time(schedule["working_hours"]["start"])
    working_end = parse_time(schedule["working_hours"]["end"])

    appointments = load_appointments()

    start_dt = parse_time(payload.start_time)
    end_dt = start_dt + timedelta(minutes=duration)

    # Check working hours compatibility
    if start_dt < working_start or end_dt > working_end:
        raise HTTPException(
            status_code=400,
            detail="Requested time is outside doctor's working hours",
        )
    
    # Check conflicts
    for appt in appointments:
        if appt["date"] != payload.date:
            continue

        booked_start = parse_time(appt["start_time"])
        booked_end = parse_time(appt["end_time"])

        if time_overlap(start_dt, end_dt, booked_start, booked_end):
            raise HTTPException(
                status_code=409,
                detail="Slot already booked",
            )

    # Save booking
    new_booking = {
        "date": payload.date,
        "start_time": payload.start_time,
        "end_time": end_dt.strftime("%H:%M"),
        "appointment_type": payload.appointment_type,
        "patient_email": payload.patient.email,
    }

    appointments.append(new_booking)

    with open(DATA_DIR / "appointments.json", "w") as f:
        json.dump(appointments, f, indent=2)

    booking_year = datetime.strptime(payload.date, "%Y-%m-%d").year
    booking_id = f"APPT-{booking_year}-{str(uuid.uuid4())[:4]}"
    confirmation_code = str(uuid.uuid4())[:6].upper()

    return BookingResponse(
        booking_id=booking_id,
        status="confirmed",
        confirmation_code=confirmation_code,
        details=BookingDetails(
            date=payload.date,
            start_time=payload.start_time,
            end_time=end_dt.strftime("%H:%M"),
            appointment_type=payload.appointment_type,
        ),
    )