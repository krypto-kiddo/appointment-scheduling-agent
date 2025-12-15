from pydantic import BaseModel, EmailStr
from typing import List


class Slot(BaseModel):
    start_time: str  # "HH:MM"
    end_time: str    # "HH:MM"
    available: bool


class AvailabilityResponse(BaseModel):
    date: str
    available_slots: List[Slot]


class Patient(BaseModel):
    name: str
    email: EmailStr
    phone: str


class BookingRequest(BaseModel):
    appointment_type: str
    date: str
    start_time: str
    patient: Patient
    reason: str


class BookingDetails(BaseModel):
    date: str
    start_time: str
    end_time: str
    appointment_type: str


class BookingResponse(BaseModel):
    booking_id: str
    status: str
    confirmation_code: str
    details: BookingDetails
