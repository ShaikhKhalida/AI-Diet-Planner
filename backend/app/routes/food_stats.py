from collections import Counter

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.food import Food
from app.models.user import User
from app.routes.auth import get_current_user


router = APIRouter(
    prefix="/api/food-stats",
    tags=["Food Database"]
)


@router.get("")
def get_food_database_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    foods = db.query(Food).all()

    category_counts = Counter(
        food.category
        for food in foods
    )

    grocery_counts = Counter(
        food.grocery_category
        for food in foods
    )

    cuisine_counts = Counter(
        food.cuisine
        for food in foods
    )

    vegetarian_count = sum(
        1
        for food in foods
        if food.vegetarian
    )

    vegan_count = sum(
        1
        for food in foods
        if food.vegan
    )

    dairy_count = sum(
        1
        for food in foods
        if food.contains_dairy
    )

    egg_count = sum(
        1
        for food in foods
        if food.contains_egg
    )

    gluten_count = sum(
        1
        for food in foods
        if food.contains_gluten
    )

    return {
        "total_foods": len(foods),

        "categories": dict(
            category_counts
        ),

        "grocery_categories": dict(
            grocery_counts
        ),

        "cuisines": dict(
            cuisine_counts
        ),

        "diet_statistics": {
            "vegetarian": vegetarian_count,
            "vegan": vegan_count,
            "contains_dairy": dairy_count,
            "contains_egg": egg_count,
            "contains_gluten": gluten_count,
        }
    }