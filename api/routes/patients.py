from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, func as sqlfunc
from typing import Optional

from ..core.database import get_db
from ..core.dependencies import get_current_doctor
from ..models.user import User
from ..models.appointment import Appointment
from ..models.consultation import Consultation

router = APIRouter(prefix="/patients", tags=["Patients"])


@router.get("")
async def get_all_patients(
    doctor: User = Depends(get_current_doctor),
    db: Session = Depends(get_db),
):
    """Get all registered patients (doctor only)."""
    patients = db.query(User).filter(User.role == "patient").order_by(User.created_at.desc()).all()
    result = []
    for p in patients:
        visit_count = db.query(sqlfunc.count(Appointment.id)).filter(Appointment.patient_id == p.id).scalar()
        result.append({
            "id": str(p.id),
            "full_name": p.full_name,
            "email": p.email,
            "mobile": p.mobile,
            "avatar_url": p.avatar_url,
            "created_at": str(p.created_at),
            "visit_count": visit_count,
        })
    return result


@router.get("/search")
async def search_patients(
    q: str = Query(..., min_length=1),
    doctor: User = Depends(get_current_doctor),
    db: Session = Depends(get_db),
):
    """Search patients by name or mobile (doctor only)."""
    patients = (
        db.query(User)
        .filter(
            User.role == "patient",
            or_(
                User.full_name.ilike(f"%{q}%"),
                User.mobile.ilike(f"%{q}%"),
            ),
        )
        .order_by(User.full_name)
        .limit(20)
        .all()
    )
    result = []
    for p in patients:
        visit_count = db.query(sqlfunc.count(Appointment.id)).filter(Appointment.patient_id == p.id).scalar()
        result.append({
            "id": str(p.id),
            "full_name": p.full_name,
            "email": p.email,
            "mobile": p.mobile,
            "created_at": str(p.created_at),
            "visit_count": visit_count,
        })
    return result


@router.get("/{patient_id}")
async def get_patient(
    patient_id: str,
    doctor: User = Depends(get_current_doctor),
    db: Session = Depends(get_db),
):
    """Get patient detail with consultation history (doctor only)."""
    patient = db.query(User).filter(User.id == patient_id, User.role == "patient").first()
    if not patient:
        # Patient may also be found via appointment records
        patient = db.query(User).filter(User.id == patient_id).first()
    
    if not patient:
        return {"error": "Patient not found"}

    consultations = (
        db.query(Consultation)
        .filter(Consultation.patient_id == patient_id)
        .order_by(Consultation.created_at.desc())
        .all()
    )

    appointments = (
        db.query(Appointment)
        .filter(Appointment.patient_id == patient_id)
        .order_by(Appointment.appointment_date.desc())
        .all()
    )

    return {
        "patient": {
            "id": str(patient.id),
            "full_name": patient.full_name,
            "email": patient.email,
            "mobile": patient.mobile,
            "created_at": str(patient.created_at),
            "visit_count": len(appointments),
        },
        "consultations": [
            {
                "id": str(c.id),
                "symptoms": c.symptoms,
                "diagnosis": c.diagnosis,
                "medicines_prescribed": c.medicines_prescribed,
                "notes": c.notes,
                "follow_up_date": str(c.follow_up_date) if c.follow_up_date else None,
                "created_at": str(c.created_at),
            }
            for c in consultations
        ],
        "appointments": [
            {
                "id": str(a.id),
                "appointment_date": str(a.appointment_date),
                "slot_start": str(a.slot_start)[:5],
                "consultation_type": a.consultation_type,
                "status": a.status,
            }
            for a in appointments
        ],
    }
