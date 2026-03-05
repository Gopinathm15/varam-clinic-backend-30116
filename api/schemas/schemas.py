from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date, time, datetime
from uuid import UUID


# ===== Auth Schemas =====
class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    mobile: Optional[str] = None


# ===== Appointment Schemas =====
class AppointmentCreate(BaseModel):
    appointment_date: date
    slot_start: str
    slot_end: str
    consultation_type: str  # clinic | video
    patient_name: str
    patient_mobile: str
    patient_email: Optional[str] = None
    notes: Optional[str] = None

class AppointmentStatusUpdate(BaseModel):
    status: str  # booked|confirmed|completed|cancelled|no_show

class SlotResponse(BaseModel):
    start: str
    end: str
    label: str
    available: bool


# ===== Consultation Schemas =====
class ConsultationCreate(BaseModel):
    patient_id: str
    appointment_id: Optional[str] = None
    symptoms: str
    diagnosis: str
    medicines_prescribed: str
    notes: Optional[str] = None
    follow_up_date: Optional[date] = None

class ConsultationUpdate(BaseModel):
    symptoms: Optional[str] = None
    diagnosis: Optional[str] = None
    medicines_prescribed: Optional[str] = None
    notes: Optional[str] = None
    follow_up_date: Optional[date] = None
    change_reason: Optional[str] = None


# ===== Feedback Schemas =====
class FeedbackCreate(BaseModel):
    rating: int
    review_text: str

class FeedbackVisibility(BaseModel):
    is_visible: bool


# ===== Dashboard Schemas =====
class DashboardStats(BaseModel):
    today_appointments: int
    total_patients: int
    total_appointments: int
    pending_followups: int
