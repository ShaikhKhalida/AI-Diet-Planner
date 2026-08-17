import hashlib
import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.profile import HealthProfile
from app.models.user import User
from app.models.diet_plan import DietPlan
from app.models.food import Food
from app.routes.auth import get_current_user
from app.services.diet_planner import generate_7_day_plan


router = APIRouter(
    prefix="/api/diet-plan",
    tags=["Diet Planner"]
)


def create_profile_signature(profile: HealthProfile) -> str:
    """
    Create a stable signature from the profile fields that
    affect personalized diet-plan generation.

    If any important profile value changes, the signature changes
    and a new diet plan will be generated.
    """

    profile_data = {
        "age": profile.age,
        "gender": profile.gender,
        "height_cm": profile.height_cm,
        "weight_kg": profile.weight_kg,
        "target_weight_kg": profile.target_weight_kg,
        "goal": profile.goal,
        "activity_level": profile.activity_level,
        "diet_type": profile.diet_type,
        "food_preferences": profile.food_preferences,
        "allergies": profile.allergies,
        "medical_conditions": profile.medical_conditions,
        "has_diabetes": profile.has_diabetes,
        "has_hypertension": profile.has_hypertension,
        "has_thyroid": profile.has_thyroid,
        "recent_surgery": profile.recent_surgery,
        "surgery_details": profile.surgery_details,
        "exercise_frequency": profile.exercise_frequency,
        "sleep_hours": profile.sleep_hours,
    }

    serialized = json.dumps(
        profile_data,
        sort_keys=True,
        default=str
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


@router.get("/7-day")
def get_7_day_diet_plan(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Return a personalized 7-day diet plan.

    If a valid plan already exists for the current user,
    return it without regenerating the plan.

    If the user's health profile has changed, generate
    a fresh plan and replace the old saved plan.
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
            detail=(
                "Health profile not found. "
                "Please create your health profile first."
            )
        )

    profile_signature = create_profile_signature(profile)

    # ---------------------------------------------------------
    # CHECK FOR EXISTING SAVED PLAN
    # ---------------------------------------------------------

    saved_plan = (
        db.query(DietPlan)
        .filter(
            DietPlan.user_id == current_user.user_id
        )
        .first()
    )

    if saved_plan:
        # Profile has not changed → reuse existing plan.
        if saved_plan.profile_signature == profile_signature:

            try:
                plan = json.loads(saved_plan.plan_data)

                return {
                    "user": {
                        "user_id": current_user.user_id,
                        "username": current_user.username,
                    },
                    "plan": plan
                }

            except (json.JSONDecodeError, TypeError):

                # Corrupted saved data.
                # Remove it and regenerate below.
                db.delete(saved_plan)
                db.commit()

    # ---------------------------------------------------------
    # GENERATE NEW PLAN
    # ---------------------------------------------------------

    try:

        plan = generate_7_day_plan(
            db=db,
            profile=profile
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    # ---------------------------------------------------------
    # SAVE NEW PLAN
    # ---------------------------------------------------------

    plan_json = json.dumps(
        plan,
        default=str
    )

    if saved_plan:

        saved_plan.plan_type = "7_day_personalized_plan"
        saved_plan.plan_data = plan_json
        saved_plan.profile_signature = profile_signature

    else:

        saved_plan = DietPlan(
            user_id=current_user.user_id,
            plan_type="7_day_personalized_plan",
            plan_data=plan_json,
            profile_signature=profile_signature
        )

        db.add(saved_plan)

    db.commit()
    db.refresh(saved_plan)

    # ---------------------------------------------------------
    # RETURN PLAN
    # ---------------------------------------------------------

    return {
        "user": {
            "user_id": current_user.user_id,
            "username": current_user.username,
        },
        "plan": plan
    }
