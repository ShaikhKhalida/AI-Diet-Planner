from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.profile import HealthProfile
from app.models.user import User
from app.routes.auth import get_current_user
from app.nutrition.calculator import calculate_nutrition_profile


router = APIRouter(
    prefix="/api/nutrition",
    tags=["Nutrition"]
)


@router.get("/profile")
def get_nutrition_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Calculate personalized nutrition information for
    the currently authenticated user.

    The user_id is obtained from the JWT.
    It is NOT accepted from the frontend.
    """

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
            detail="Health profile not found. Please create your health profile first."
        )

    try:
        nutrition = calculate_nutrition_profile(profile)

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    return {
        "user": {
            "user_id": current_user.user_id,
            "username": current_user.username,
        },

        "nutrition": nutrition,

        "disclaimer": (
            "These calculations are estimates for planning purposes "
            "and are not medical advice or a medical prescription."
        )
    }