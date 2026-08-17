from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.profile import HealthProfile
from app.models.user import User
from app.routes.auth import get_current_user
from app.services.meal_replacement import find_meal_replacement


router = APIRouter(
    prefix="/api/meal-replacement",
    tags=["Meal Replacement"]
)


@router.get("/{food_id}")
def replace_meal(
    food_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Find a safe alternative to a selected food
    for the currently authenticated user.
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
            detail="Health profile not found."
        )

    try:

        result = find_meal_replacement(
            db=db,
            profile=profile,
            food_id=food_id,
        )

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    return {
        "user_id": current_user.user_id,
        "result": result,
    }