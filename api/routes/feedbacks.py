from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.dependencies import get_current_user, get_current_doctor
from ..models.user import User
from ..models.feedback import Feedback
from ..schemas.schemas import FeedbackCreate, FeedbackVisibility

router = APIRouter(prefix="/feedbacks", tags=["Feedbacks"])


@router.get("")
async def get_feedbacks(db: Session = Depends(get_db)):
    """Get all visible feedbacks (public)."""
    feedbacks = (
        db.query(Feedback, User)
        .join(User, Feedback.patient_id == User.id)
        .filter(Feedback.is_visible == True)
        .order_by(Feedback.created_at.desc())
        .all()
    )
    return [
        {
            "id": str(f.id),
            "reviewer_name": u.full_name,
            "rating": f.rating,
            "review_text": f.review_text,
            "created_at": str(f.created_at),
        }
        for f, u in feedbacks
    ]


@router.post("")
async def submit_feedback(
    data: FeedbackCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Submit feedback (authenticated patient)."""
    if data.rating < 1 or data.rating > 5:
        raise HTTPException(status_code=400, detail="Rating must be 1-5")
    
    feedback = Feedback(
        patient_id=user.id,
        rating=data.rating,
        review_text=data.review_text,
    )
    db.add(feedback)
    db.commit()
    return {"message": "Feedback submitted successfully"}


@router.put("/{feedback_id}/visibility")
async def toggle_visibility(
    feedback_id: str,
    data: FeedbackVisibility,
    doctor: User = Depends(get_current_doctor),
    db: Session = Depends(get_db),
):
    """Toggle feedback visibility (doctor only)."""
    feedback = db.query(Feedback).filter(Feedback.id == feedback_id).first()
    if not feedback:
        raise HTTPException(status_code=404, detail="Feedback not found")
    feedback.is_visible = data.is_visible
    db.commit()
    return {"message": "Visibility updated"}
