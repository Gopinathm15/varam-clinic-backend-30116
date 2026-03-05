from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..core.database import get_db
from ..core.dependencies import get_current_user
from ..models.user import User
from ..schemas.schemas import ProfileUpdate

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.get("/me")
async def get_me(user: User = Depends(get_current_user)):
    """Get current user profile. User is auto-provisioned by auth dependency if linking for first time."""
    return {
        "id": str(user.id),
        "full_name": user.full_name,
        "email": user.email,
        "mobile": user.mobile,
        "role": user.role,
        "avatar_url": user.avatar_url,
        "created_at": str(user.created_at),
    }

@router.put("/me")
async def update_profile(
    data: ProfileUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update user profile."""
    if data.full_name:
        user.full_name = data.full_name
    if data.mobile:
        user.mobile = data.mobile
    db.commit()
    return {"message": "Profile updated", "user": {"id": str(user.id), "full_name": user.full_name, "mobile": user.mobile}}
