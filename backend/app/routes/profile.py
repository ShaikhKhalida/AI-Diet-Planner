from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.profile import HealthProfile
from app.routes.auth import get_current_user
from app.models.user import User


router = APIRouter(
    prefix="/api/profile",
    tags=["Health Profile"]
)


class ProfileRequest(BaseModel):
    age: int
    gender: str

    height_cm: float
    weight_kg: float
    target_weight_kg: float

    goal: str
    activity_level: str

    diet_type: str

    food_preferences: str | None = None
    allergies: str | None = None
    medical_conditions: str | None = None

    has_diabetes: bool = False
    has_hypertension: bool = False
    has_thyroid: bool = False

    recent_surgery: bool = False
    surgery_details: str | None = None

    exercise_frequency: str | None = None
    sleep_hours: float | None = None


@router.post("")
def create_profile(
    data: ProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    existing_profile = (
        db.query(HealthProfile)
        .filter(
            HealthProfile.user_id == current_user.user_id
        )
        .first()
    )

    if existing_profile:
        raise HTTPException(
            status_code=400,
            detail="Health profile already exists"
        )

    profile = HealthProfile(
        user_id=current_user.user_id,
        **data.model_dump()
    )

    db.add(profile)
    db.commit()
    db.refresh(profile)

    return {
        "message": "Health profile created successfully",
        "user_id": current_user.user_id
    }


@router.get("")
def get_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    profile = (
        db.query(HealthProfile)
        .filter(
            HealthProfile.user_id == current_user.user_id
        )
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Health profile not found"
        )

    return profile
@router.put("")
def update_profile(
    data: ProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    profile = (
        db.query(HealthProfile)
        .filter(
            HealthProfile.user_id == current_user.user_id
        )
        .first()
    )

    if not profile:
        raise HTTPException(
            status_code=404,
            detail="Health profile not found"
        )

    for field, value in data.model_dump().items():
        setattr(profile, field, value)

    db.commit()
    db.refresh(profile)

    return {
        "message": "Health profile updated successfully",
        "user_id": current_user.user_id
    }