from sqlalchemy import Column, Integer, String, Float, Boolean

from app.database import Base


class Food(Base):
    __tablename__ = "foods"

    id = Column(Integer, primary_key=True, index=True)

    # =========================================================
    # BASIC INFORMATION
    # =========================================================

    name = Column(String, nullable=False, index=True)

    category = Column(String, nullable=False)

    cuisine = Column(
        String,
        default="Indian"
    )

    # =========================================================
    # SERVING INFORMATION
    # =========================================================

    serving_size_g = Column(
        Float,
        nullable=False
    )

    serving_unit = Column(
        String,
        default="serving"
    )

    # =========================================================
    # NUTRITION
    # =========================================================

    calories = Column(
        Float,
        nullable=False
    )

    protein_g = Column(
        Float,
        nullable=False
    )

    carbohydrates_g = Column(
        Float,
        nullable=False
    )

    fat_g = Column(
        Float,
        nullable=False
    )

    fiber_g = Column(
        Float,
        default=0
    )

    sugar_g = Column(
        Float,
        default=0
    )

    added_sugar_g = Column(
        Float,
        default=0
    )

    sodium_mg = Column(
        Float,
        default=0
    )

    # =========================================================
    # DIET INFORMATION
    # =========================================================

    vegetarian = Column(
        Boolean,
        default=True
    )

    vegan = Column(
        Boolean,
        default=False
    )

    contains_dairy = Column(
        Boolean,
        default=False
    )

    contains_egg = Column(
        Boolean,
        default=False
    )

    contains_gluten = Column(
        Boolean,
        default=False
    )

    # =========================================================
    # ALLERGIES / TAGS
    # =========================================================

    allergens = Column(
        String,
        default=""
    )

    tags = Column(
        String,
        default=""
    )

    # =========================================================
    # GROCERY INFORMATION
    # =========================================================

    ingredients = Column(
        String,
        default=""
    )

    grocery_category = Column(
        String,
        default="other"
    )

    grocery_items = Column(
        String,
        default=""
    )
    
        # =========================================================
    # MEAL INTELLIGENCE
    # =========================================================

    food_role = Column(
        String,
        default="other"
    )

    meal_types = Column(
        String,
        default=""
    )