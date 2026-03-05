from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func as sqlfunc
from datetime import date, time, datetime
from typing import Optional

from ..core.database import get_db
from ..core.dependencies import get_current_user, get_current_doctor
from ..models.user import User
from ..models.appointment import Appointment
from ..schemas.schemas import AppointmentCreate, AppointmentStatusUpdate

router = APIRouter(prefix="/appointments", tags=["Appointments"])

# Clinic operating hours
SESSIONS = {
    0: [("10:00", "12:30"), ("17:00", "21:00")],  # Monday
    1: [("10:00", "12:30"), ("17:00", "21:00")],
    2: [("10:00", "12:30"), ("17:00", "21:00")],
    3: [("10:00", "12:30"), ("17:00", "21:00")],
    4: [("10:00", "12:30"), ("17:00", "21:00")],
    5: [("10:00", "12:30"), ("17:00", "21:00")],  # Saturday
    6: [("10:00", "19:00")],  # Sunday
}
SLOT_MINUTES = 30


@router.get("/slots")
async def get_available_slots(
    date_str: str = Query(..., alias="date"),
    db: Session = Depends(get_db),
):
    """Get available time slots for a given date."""
    try:
        target_date = date.fromisoformat(date_str)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

    day_of_week = target_date.weekday()
    sessions = SESSIONS.get(day_of_week, [])
    
    # Get booked slots for this date
    booked = db.query(Appointment).filter(
        Appointment.appointment_date == target_date,
        Appointment.status.in_(["booked", "confirmed"]),
    ).all()
    booked_times = {(str(a.slot_start)[:5]) for a in booked}

    slots = []
    for start_str, end_str in sessions:
        start_h, start_m = map(int, start_str.split(":"))
        end_h, end_m = map(int, end_str.split(":"))
        current = start_h * 60 + start_m
        end_min = end_h * 60 + end_m

        while current + SLOT_MINUTES <= end_min:
            h, m = divmod(current, 60)
            nh, nm = divmod(current + SLOT_MINUTES, 60)
            slot_key = f"{h:02d}:{m:02d}"
            period_s = "AM" if h < 12 else "PM"
            period_e = "AM" if nh < 12 else "PM"
            h12 = h if h <= 12 else h - 12
            nh12 = nh if nh <= 12 else nh - 12
            if h12 == 0: h12 = 12
            if nh12 == 0: nh12 = 12

            slots.append({
                "start": slot_key,
                "end": f"{nh:02d}:{nm:02d}",
                "label": f"{h12}:{m:02d} {period_s} - {nh12}:{nm:02d} {period_e}",
                "available": slot_key not in booked_times,
            })
            current += SLOT_MINUTES

    return slots


@router.post("/book")
async def book_appointment(
    data: AppointmentCreate,
    db: Session = Depends(get_db),
):
    """Book a new appointment without authentication."""
    # Check for double booking
    start_time = time(*map(int, data.slot_start.split(":")))
    existing = db.query(Appointment).filter(
        Appointment.appointment_date == data.appointment_date,
        Appointment.slot_start == start_time,
        Appointment.status.in_(["booked", "confirmed"]),
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="This slot is already booked")

    # If the user isn't authenticated, we can optionally search for them by email
    patient = db.query(User).filter(User.email == data.patient_email).first()

    appointment = Appointment(
        patient_id=patient.id if patient else None,
        appointment_date=data.appointment_date,
        slot_start=start_time,
        slot_end=time(*map(int, data.slot_end.split(":"))),
        consultation_type=data.consultation_type,
        status="booked",
        patient_name=data.patient_name,
        patient_mobile=data.patient_mobile,
        patient_email=data.patient_email,
        notes=data.notes,
    )
    db.add(appointment)
    db.commit()
    db.refresh(appointment)
    return {"id": str(appointment.id), "message": "Appointment booked successfully"}


@router.get("/my")
async def get_my_appointments(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """Get current patient's appointments."""
    appointments = db.query(Appointment).filter(Appointment.patient_id == user.id).order_by(Appointment.appointment_date.desc()).all()
    return [_format_appointment(a) for a in appointments]


@router.get("")
async def get_all_appointments(
    date_str: Optional[str] = Query(None, alias="date"),
    status: Optional[str] = None,
    doctor: User = Depends(get_current_doctor),
    db: Session = Depends(get_db),
):
    """Get all appointments (doctor only), with optional filters."""
    query = db.query(Appointment)
    if date_str:
        query = query.filter(Appointment.appointment_date == date.fromisoformat(date_str))
    if status:
        query = query.filter(Appointment.status == status)
    appointments = query.order_by(Appointment.appointment_date.desc(), Appointment.slot_start).all()
    return [_format_appointment(a) for a in appointments]


@router.put("/{appointment_id}/status")
async def update_appointment_status(
    appointment_id: str,
    data: AppointmentStatusUpdate,
    doctor: User = Depends(get_current_doctor),
    db: Session = Depends(get_db),
):
    """Update appointment status (doctor only)."""
    appointment = db.query(Appointment).filter(Appointment.id == appointment_id).first()
    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")
    appointment.status = data.status
    db.commit()
    return {"message": "Status updated"}


def _format_appointment(a: Appointment) -> dict:
    return {
        "id": str(a.id),
        "patient_id": str(a.patient_id) if a.patient_id else None,
        "appointment_date": str(a.appointment_date),
        "slot_start": str(a.slot_start)[:5],
        "slot_end": str(a.slot_end)[:5],
        "consultation_type": a.consultation_type,
        "status": a.status,
        "patient_name": a.patient_name,
        "patient_mobile": a.patient_mobile,
        "patient_email": a.patient_email,
        "notes": a.notes,
        "created_at": str(a.created_at),
    }
