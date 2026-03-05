import uuid
from sqlalchemy import Column, String, Date, Time, Text, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from ..core.database import Base

class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    patient_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    appointment_date = Column(Date, nullable=False, index=True)
    slot_start = Column(Time, nullable=False)
    slot_end = Column(Time, nullable=False)
    consultation_type = Column(String(20), nullable=False)  # clinic | video
    status = Column(String(20), nullable=False, default="booked", index=True)  # booked|confirmed|completed|cancelled|no_show
    patient_name = Column(String(255), nullable=False)
    patient_mobile = Column(String(20), nullable=False)
    patient_email = Column(String(255))
    notes = Column(Text)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
