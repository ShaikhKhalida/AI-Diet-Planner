from typing import Dict, Any

from sqlalchemy.orm import Session

from app.models.food import Food
from app.models.profile import HealthProfile
from app.routes.foods import (
    food_matches_allergies,
    food_matches_diet,
    food_matches_medical_safety,
)
from app.safety.validator import validate_food


def get_safe_food_pool(
    db: Session,
    profile: HealthProfile,
):
    """
    Return foods that are compatible with the user's
    diet, allergies and medical safety rules.
    """

    foods = db.query(Food).all()

    allergies = []

    if profile.allergies:
        allergies = [
            item.strip().lower()
            for item in profile.allergies.split(",")
            if item.strip()
        ]

    safe_foods = []

    for food in foods:

        # Diet type
        if not food_matches_diet(
            food,
            profile.diet_type
        ):
            continue

        # Allergies
        if not food_matches_allergies(
            food,
            allergies
        ):
            continue

        # Database safety
        database_safe, _ = food_matches_medical_safety(
            food,
            profile
        )

        if not database_safe:
            continue

        # Existing safety validator
        validation = validate_food(
            food.name,
            profile
        )

        if not validation["safe"]:
            continue

        safe_foods.append(food)

    return safe_foods


def food_to_response(food: Food) -> Dict[str, Any]:

    return {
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

        "vegetarian": food.vegetarian,
        "vegan": food.vegan,
        "allergens": food.allergens,
        "tags": food.tags,
    }


def calculate_replacement_score(
    food: Food,
    current_food: Food,
    profile: HealthProfile,
) -> float:
    """
    Lower score means a better replacement.

    We prioritize:
    1. Same meal category
    2. Similar calories
    3. Similar protein
    4. Similar nutrition
    5. Medical safety
    """

    calorie_difference = abs(
        food.calories - current_food.calories
    )

    protein_difference = abs(
        food.protein_g - current_food.protein_g
    )

    carb_difference = abs(
        food.carbohydrates_g
        - current_food.carbohydrates_g
    )

    score = (
        calorie_difference
        + (protein_difference * 5)
        + (carb_difference * 1.5)
    )

    # Prefer foods with similar category.
    if food.category != current_food.category:
        score += 100

    # Diabetes-aware preference.
    if profile.has_diabetes:
        score += food.added_sugar_g * 10

    # Hypertension-aware preference.
    if profile.has_hypertension:
        score += food.sodium_mg / 100

    # Prefer fiber.
    if food.fiber_g >= 4:
        score -= 10

    return score


def find_meal_replacement(
    db: Session,
    profile: HealthProfile,
    food_id: int,
) -> Dict[str, Any]:

    current_food = (
        db.query(Food)
        .filter(
            Food.id == food_id
        )
        .first()
    )

    if not current_food:
        raise ValueError(
            "Food not found."
        )

    safe_foods = get_safe_food_pool(
        db,
        profile
    )

    # Never return the exact same food.
    alternatives = [
        food
        for food in safe_foods
        if food.id != current_food.id
    ]

    if not alternatives:
        raise ValueError(
            "No safe replacement is available for this food."
        )

    ranked = sorted(
        alternatives,
        key=lambda food: calculate_replacement_score(
            food=food,
            current_food=current_food,
            profile=profile,
        )
    )

    replacement = ranked[0]

    return {
        "original_food": food_to_response(
            current_food
        ),

        "replacement": food_to_response(
            replacement
        ),

        "reason": (
            "Replacement selected based on nutrition "
            "similarity, user's diet preferences and "
            "medical safety filters."
        ),

        "safety": {
            "checked": True,
            "medical_rules_applied": True,
            "allergy_rules_applied": True,
        },
    }