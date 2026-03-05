from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func as sqlfunc
from datetime import date

from ..core.database import get_db
from ..core.dependencies import get_current_doctor
from ..models.user import User
from ..models.appointment import Appointment
from ..models.consultation import Consultation

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/stats")
async def get_dashboard_stats(
    doctor: User = Depends(get_current_doctor),
    db: Session = Depends(get_db),
):
    """Get dashboard statistics (doctor only)."""
    today = date.today()

    today_appointments = db.query(sqlfunc.count(Appointment.id)).filter(
        Appointment.appointment_date == today
    ).scalar()

    total_patients = db.query(sqlfunc.count(User.id)).filter(User.role == "patient").scalar()

    total_appointments = db.query(sqlfunc.count(Appointment.id)).scalar()

    pending_followups = db.query(sqlfunc.count(Consultation.id)).filter(
        Consultation.follow_up_date != None,
        Consultation.follow_up_date >= today,
    ).scalar()

    return {
        "today_appointments": today_appointments or 0,
        "total_patients": total_patients or 0,
        "total_appointments": total_appointments or 0,
        "pending_followups": pending_followups or 0,
    }
