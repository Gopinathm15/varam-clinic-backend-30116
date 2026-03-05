from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import json

from ..core.database import get_db
from ..core.dependencies import get_current_doctor
from ..models.user import User
from ..models.consultation import Consultation, ConsultationAudit
from ..schemas.schemas import ConsultationCreate, ConsultationUpdate

router = APIRouter(prefix="/consultations", tags=["Consultations"])


@router.post("")
async def create_consultation(
    data: ConsultationCreate,
    doctor: User = Depends(get_current_doctor),
    db: Session = Depends(get_db),
):
    """Create a new consultation record (doctor only)."""
    consultation = Consultation(
        patient_id=data.patient_id,
        appointment_id=data.appointment_id,
        doctor_id=doctor.id,
        symptoms=data.symptoms,
        diagnosis=data.diagnosis,
        medicines_prescribed=data.medicines_prescribed,
        notes=data.notes,
        follow_up_date=data.follow_up_date,
    )
    db.add(consultation)
    db.commit()
    db.refresh(consultation)
    return {"id": str(consultation.id), "message": "Consultation created"}


@router.put("/{consultation_id}")
async def update_consultation(
    consultation_id: str,
    data: ConsultationUpdate,
    doctor: User = Depends(get_current_doctor),
    db: Session = Depends(get_db),
):
    """Update a consultation record with audit trail (doctor only)."""
    consultation = db.query(Consultation).filter(Consultation.id == consultation_id).first()
    if not consultation:
        raise HTTPException(status_code=404, detail="Consultation not found")

    # Save old values for audit
    old_values = {
        "symptoms": consultation.symptoms,
        "diagnosis": consultation.diagnosis,
        "medicines_prescribed": consultation.medicines_prescribed,
        "notes": consultation.notes,
        "follow_up_date": str(consultation.follow_up_date) if consultation.follow_up_date else None,
    }

    # Apply updates
    new_values = {}
    if data.symptoms is not None:
        consultation.symptoms = data.symptoms
        new_values["symptoms"] = data.symptoms
    if data.diagnosis is not None:
        consultation.diagnosis = data.diagnosis
        new_values["diagnosis"] = data.diagnosis
    if data.medicines_prescribed is not None:
        consultation.medicines_prescribed = data.medicines_prescribed
        new_values["medicines_prescribed"] = data.medicines_prescribed
    if data.notes is not None:
        consultation.notes = data.notes
        new_values["notes"] = data.notes
    if data.follow_up_date is not None:
        consultation.follow_up_date = data.follow_up_date
        new_values["follow_up_date"] = str(data.follow_up_date)

    # Create audit entry
    if new_values:
        audit = ConsultationAudit(
            consultation_id=consultation_id,
            edited_by=doctor.id,
            old_values=old_values,
            new_values=new_values,
            change_reason=data.change_reason,
        )
        db.add(audit)

    db.commit()
    return {"message": "Consultation updated"}


@router.get("/patient/{patient_id}")
async def get_patient_consultations(
    patient_id: str,
    doctor: User = Depends(get_current_doctor),
    db: Session = Depends(get_db),
):
    """Get all consultations for a patient (doctor only)."""
    consultations = (
        db.query(Consultation)
        .filter(Consultation.patient_id == patient_id)
        .order_by(Consultation.created_at.desc())
        .all()
    )
    return [
        {
            "id": str(c.id),
            "appointment_id": str(c.appointment_id) if c.appointment_id else None,
            "symptoms": c.symptoms,
            "diagnosis": c.diagnosis,
            "medicines_prescribed": c.medicines_prescribed,
            "notes": c.notes,
            "follow_up_date": str(c.follow_up_date) if c.follow_up_date else None,
            "created_at": str(c.created_at),
            "updated_at": str(c.updated_at),
        }
        for c in consultations
    ]
