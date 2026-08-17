from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.profile import HealthProfile
from app.models.user import User
from app.routes.auth import get_current_user
from app.safety.rules import get_safety_flags
from app.safety.validator import validate_food


router = APIRouter(
    prefix="/api/safety",
    tags=["Safety Engine"]
)


class FoodCheckRequest(BaseModel):
    food_name: str


@router.get("/profile")
def profile_safety(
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

    return {
        "user_id": current_user.user_id,
        "safety_flags": get_safety_flags(profile)
    }


@router.post("/check-food")
def check_food(
    data: FoodCheckRequest,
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

    return validate_food(
        data.food_name,
        profile
    )