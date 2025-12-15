# Mock Calendly API – Medical Appointment Scheduling

This project implements a **mock Calendly-style scheduling backend** for a medical clinic, built as part of an interview assessment.  
The focus is on **correct scheduling logic, clean API contracts, and spec compliance**

---

## 🎯 Scope of This Implementation

Implemented features:

- Mock Calendly API endpoints using **FastAPI**
- Dynamic availability calculation based on:
  - Doctor working hours
  - Appointment type duration
  - Existing bookings
- Appointment booking with conflict prevention
- Clean, deterministic JSON responses matching the assessment examples

---

## 🧠 Appointment Types & Durations

| Appointment Type | Duration |
|------------------|----------|
| consultation     | 30 mins  |
| followup         | 15 mins  |
| physical         | 45 mins  |
| specialist       | 60 mins  |

---

## 📁 Project Structure

```
appointment-scheduling-agent/
├── README.md
├── requirements.txt
├── backend/
│   ├── main.py
│   ├── api/
│   │   └── calendly.py
│   ├── models/
│   │   └── schemas.py
│   ├── data/
│   │   ├── doctor_schedule.json
│   │   └── appointments.json
│   └── utils/
│       └── time_utils.py
```

---

## 🚀 Setup Instructions

### 1. Create virtual environment (recommended)
```bash
python -m venv venv
venv\Scripts\activate #Windows specific
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the server
```bash
uvicorn backend.main:app --reload
```

API will be available at:
```
http://127.0.0.1:8000
```

Swagger UI:
```
http://127.0.0.1:8000/docs
```

---

## 📡 API Endpoints

### 1️⃣ Get Availability

**GET** `/api/calendly/availability`

**Query Parameters**
- `date` — `YYYY-MM-DD`
- `appointment_type` — `consultation | followup | physical | specialist`

**Example Request**
```
GET /api/calendly/availability?date=2024-01-15&appointment_type=consultation
```

**Example Response**
```json
{
  "date": "2024-01-15",
  "available_slots": [
    { "start_time": "09:00", "end_time": "09:30", "available": true },
    { "start_time": "09:30", "end_time": "10:00", "available": false }
  ]
}
```

---

### 2️⃣ Book Appointment

**POST** `/api/calendly/book`

**Request Body**
```json
{
  "appointment_type": "consultation",
  "date": "2024-01-15",
  "start_time": "10:00",
  "patient": {
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1-555-0100"
  },
  "reason": "Annual checkup"
}
```

**Successful Response**
```json
{
  "booking_id": "APPT-2024-001",
  "status": "confirmed",
  "confirmation_code": "ABC123",
  "details": {
    "date": "2024-01-15",
    "start_time": "10:00",
    "end_time": "10:30",
    "appointment_type": "consultation"
  }
}
```

---

## ⚙️ Scheduling Logic Highlights

- Slots are generated dynamically within doctor working hours
- Appointment duration is derived from appointment type
- Overlapping appointments are prevented
- Booking outside working hours is rejected
- Availability reflects real-time booking state

---

## 🚨 Error Handling

- Invalid appointment type → `400 Bad Request`
- Slot already booked → `409 Conflict`
- Booking outside working hours → `400 Bad Request`
- Invalid payload → automatic FastAPI validation error

---

## 🧪 Testing

Endpoints can be tested using:
- Swagger UI
- Postman
- curl

No frontend or automated test runner is required for this assessment.

---

## 🔮 Future Enhancements (Out of Scope)

- Slot limiting / pagination
- Time-of-day filtering (morning / afternoon)
- Real Calendly API integration

---

