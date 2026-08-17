from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.food import Food
from app.models.profile import HealthProfile
from app.models.user import User
from app.routes.auth import get_current_user


router = APIRouter(
    prefix="/api/foods",
    tags=["Foods"]
)


def parse_list(value: str | None):
    """
    Convert comma-separated profile values into a clean list.

    Example:
    "peanuts, milk, eggs"
    ->
    ["peanuts", "milk", "eggs"]
    """

    if not value:
        return []

    return [
        item.strip().lower()
        for item in value.split(",")
        if item.strip()
    ]


def food_matches_allergies(food: Food, allergies: list[str]) -> bool:
    """
    Return True if food conflicts with any user allergy.
    """

    if not allergies:
        return True

    food_allergens = (food.allergens or "").lower()
    food_name = (food.name or "").lower()
    food_tags = (food.tags or "").lower()

    for allergy in allergies:

        if allergy in food_allergens:
            return False

        if allergy in food_name:
            return False

        if allergy in food_tags:
            return False

    return True


def food_matches_diet(food: Food, diet_type: str | None) -> bool:
    """
    Match food against user's diet preference.
    """

    if not diet_type:
        return True

    diet = diet_type.strip().lower()

    if diet in ["vegetarian", "veg"]:
        return food.vegetarian is True

    if diet in ["vegan"]:
        return food.vegan is True

    if diet in ["non-vegetarian", "non vegetarian", "nonveg", "non_vegetarian"]:
        return True

    return True


def food_matches_medical_safety(
    food: Food,
    profile: HealthProfile
) -> tuple[bool, list[str]]:
    """
    Nutrition-based safety screening.

    This does NOT replace the existing safety engine.
    It provides an additional database-level filter.
    """

    reasons = []

    food_name = (food.name or "").lower()
    tags = (food.tags or "").lower()

    # ---------------------------------------------------------
    # Diabetes
    # ---------------------------------------------------------

    if profile.has_diabetes:

        if food.added_sugar_g > 10:
            reasons.append(
                "High added sugar for diabetes-aware planning"
            )

        if "sugary" in tags or "added_sugar" in tags:
            reasons.append(
                "Added-sugar food should be avoided in diabetes-aware planning"
            )

    # ---------------------------------------------------------
    # Hypertension
    # ---------------------------------------------------------

    if profile.has_hypertension:

        if food.sodium_mg > 600:
            reasons.append(
                "High sodium for hypertension-aware planning"
            )

    # ---------------------------------------------------------
    # Existing safety keyword protection
    # ---------------------------------------------------------

    unsafe_keywords = [
        "soft drink",
        "soda",
        "sugary drink",
        "sugary beverage",
    ]

    if profile.has_diabetes:

        for keyword in unsafe_keywords:

            if keyword in food_name:
                reasons.append(
                    f"Potential diabetes-related conflict: {keyword}"
                )

                break

    return len(reasons) == 0, reasons


@router.get("")
def get_foods(
    category: str | None = Query(default=None),
    search: str | None = Query(default=None),
    high_protein: bool = Query(default=False),
    max_calories: float | None = Query(default=None),
    min_protein: float | None = Query(default=None),

    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Return foods suitable for the currently authenticated user.
    """

    profile = (
        db.query(HealthProfile)
        .filter(
            HealthProfile.user_id == current_user.user_id
        )
        .first()
    )

    if not profile:
        return {
            "user_id": current_user.user_id,
            "foods": [],
            "message": "Create your health profile first."
        }

    query = db.query(Food)

    # ---------------------------------------------------------
    # Category filter
    # ---------------------------------------------------------

    if category:
        query = query.filter(
            Food.category == category.lower()
        )

    # ---------------------------------------------------------
    # Search filter
    # ---------------------------------------------------------

    if search:

        search_value = f"%{search.lower()}%"

        query = query.filter(
            Food.name.ilike(search_value)
        )

    # ---------------------------------------------------------
    # Nutrition filters
    # ---------------------------------------------------------

    if high_protein:
        query = query.filter(
            Food.protein_g >= 10
        )

    if max_calories is not None:
        query = query.filter(
            Food.calories <= max_calories
        )

    if min_protein is not None:
        query = query.filter(
            Food.protein_g >= min_protein
        )

    foods = query.all()

    allergies = parse_list(profile.allergies)

    result = []

    for food in foods:

        # Diet filter
        if not food_matches_diet(
            food,
            profile.diet_type
        ):
            continue

        # Allergy filter
        if not food_matches_allergies(
            food,
            allergies
        ):
            continue

        # Medical filter
        is_safe, reasons = food_matches_medical_safety(
            food,
            profile
        )

        if not is_safe:
            continue

        result.append({
            "id": food.id,
            "name": food.name,
            "category": food.category,
            "cuisine": food.cuisine,
            "serving_size_g": food.serving_size_g,

            "nutrition": {
                "calories": food.calories,
                "protein_g": food.protein_g,
                "carbohydrates_g": food.carbohydrates_g,
                "fat_g": food.fat_g,
                "fiber_g": food.fiber_g,
                "sugar_g": food.sugar_g,
                "added_sugar_g": food.added_sugar_g,
                "sodium_mg": food.sodium_mg,
            },

            "diet": {
                "vegetarian": food.vegetarian,
                "vegan": food.vegan,
            },

            "allergens": food.allergens,
            "tags": food.tags,
        })

    return {
        "user_id": current_user.user_id,
        "count": len(result),
        "foods": result
    }