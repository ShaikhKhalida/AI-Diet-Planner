from app.database import SessionLocal
from app.models.food import Food


# ============================================================
# CLASSIFICATION HELPERS
# ============================================================

def text_for(food: Food) -> str:

    return " ".join([
        (food.name or "").lower(),
        (food.tags or "").lower(),
        (food.grocery_category or "").lower(),
    ])


def classify_food(food: Food):

    text = text_for(food)

    grocery = (
        food.grocery_category or ""
    ).lower()

    name = (
        food.name or ""
    ).lower()

    # ========================================================
    # BEVERAGES
    # ========================================================

    beverage_words = [
        "juice",
        "tea",
        "coffee",
        "milk",
        "lassi",
        "buttermilk",
        "water",
        "drink",
        "beverage",
        "shake",
    ]

    if (
        grocery == "dairy"
        and "milk" in name
    ):
        return (
            "beverage",
            "breakfast,morning_snack,evening_snack"
        )

    if any(
        word in text
        for word in beverage_words
    ):
        return (
            "beverage",
            "breakfast,morning_snack,evening_snack"
        )

    # ========================================================
    # FRUITS
    # ========================================================

    if grocery == "fruits":

        return (
            "fruit",
            "breakfast,morning_snack,evening_snack"
        )

    fruit_words = [
        "apple",
        "banana",
        "mango",
        "orange",
        "papaya",
        "guava",
        "grapes",
        "watermelon",
        "melon",
        "pineapple",
        "pomegranate",
        "pear",
        "peach",
        "plum",
        "fig",
        "dates",
        "fruit",
    ]

    if any(
        word in name
        for word in fruit_words
    ):
        return (
            "fruit",
            "breakfast,morning_snack,evening_snack"
        )

    # ========================================================
    # NUTS / SEEDS
    # ========================================================

    if grocery == "nuts_seeds":

        return (
            "nuts_seeds",
            "breakfast,morning_snack,evening_snack"
        )

    nut_words = [
        "almond",
        "cashew",
        "walnut",
        "pistachio",
        "peanut",
        "groundnut",
        "sesame",
        "sunflower seed",
        "pumpkin seed",
        "flax",
        "chia",
        "seed",
    ]

    if any(
        word in name
        for word in nut_words
    ):
        return (
            "nuts_seeds",
            "breakfast,morning_snack,evening_snack"
        )

    # ========================================================
    # DAIRY
    # ========================================================

    if grocery == "dairy":

        return (
            "dairy",
            "breakfast,morning_snack,evening_snack,lunch,dinner"
        )

    dairy_words = [
        "paneer",
        "curd",
        "yogurt",
        "yoghurt",
        "cheese",
        "milk",
        "ghee",
        "butter",
    ]

    if any(
        word in name
        for word in dairy_words
    ):
        return (
            "dairy",
            "breakfast,morning_snack,evening_snack,lunch,dinner"
        )

    # ========================================================
    # EGGS
    # ========================================================

    if grocery == "eggs":

        return (
            "protein",
            "breakfast,lunch,dinner"
        )

    if "egg" in name:

        return (
            "protein",
            "breakfast,lunch,dinner"
        )

    # ========================================================
    # MEAT
    # ========================================================

    if grocery == "meat":

        return (
            "protein",
            "lunch,dinner"
        )

    meat_words = [
        "chicken",
        "mutton",
        "lamb",
        "goat",
        "beef",
        "pork",
        "meat",
    ]

    if any(
        word in name
        for word in meat_words
    ):
        return (
            "protein",
            "lunch,dinner"
        )

    # ========================================================
    # SEAFOOD
    # ========================================================

    if grocery == "seafood":

        return (
            "protein",
            "lunch,dinner"
        )

    seafood_words = [
        "fish",
        "prawn",
        "shrimp",
        "crab",
        "sardine",
        "rohu",
        "pomfret",
        "mackerel",
        "tuna",
        "salmon",
    ]

    if any(
        word in name
        for word in seafood_words
    ):
        return (
            "protein",
            "lunch,dinner"
        )

    # ========================================================
    # PULSES
    # ========================================================

    if grocery == "pulses":

        return (
            "protein",
            "breakfast,lunch,dinner"
        )

    pulse_words = [
        "dal",
        "lentil",
        "chickpea",
        "chana",
        "rajma",
        "kidney bean",
        "moong",
        "mung",
        "urad",
        "toor",
        "tur dal",
        "masoor",
        "peas",
        "bean",
    ]

    if any(
        word in name
        for word in pulse_words
    ):
        return (
            "protein",
            "breakfast,lunch,dinner"
        )

    # ========================================================
    # GRAINS
    # ========================================================

    if grocery == "grains":

        return (
            "grain",
            "breakfast,lunch,dinner"
        )

    grain_words = [
        "rice",
        "wheat",
        "roti",
        "chapati",
        "atta",
        "oat",
        "oats",
        "millet",
        "ragi",
        "bajra",
        "jowar",
        "barley",
        "quinoa",
        "poha",
        "flattened rice",
        "semolina",
        "suji",
        "sooji",
    ]

    if any(
        word in name
        for word in grain_words
    ):
        return (
            "grain",
            "breakfast,lunch,dinner"
        )

    # ========================================================
    # VEGETABLES
    # ========================================================

    if grocery == "vegetables":

        return (
            "vegetable",
            "lunch,dinner,breakfast"
        )

    vegetable_words = [
        "spinach",
        "palak",
        "tomato",
        "onion",
        "carrot",
        "cabbage",
        "cauliflower",
        "broccoli",
        "okra",
        "bhindi",
        "brinjal",
        "eggplant",
        "potato",
        "sweet potato",
        "peas",
        "beans",
        "cucumber",
        "bottle gourd",
        "lauki",
        "pumpkin",
        "radish",
        "beetroot",
        "turnip",
        "capsicum",
        "pepper",
        "mushroom",
        "drumstick",
    ]

    if any(
        word in name
        for word in vegetable_words
    ):
        return (
            "vegetable",
            "lunch,dinner,breakfast"
        )

    # ========================================================
    # OILS
    # ========================================================

    if grocery == "oils":

        return (
            "oil",
            "lunch,dinner"
        )

    # ========================================================
    # SPICES
    # ========================================================

    if grocery == "spices":

        return (
            "seasoning",
            "lunch,dinner,breakfast"
        )

    # ========================================================
    # SALADS
    # ========================================================

    if food.category == "salad":

        return (
            "vegetable",
            "lunch,dinner"
        )

    # ========================================================
    # EXISTING BREAKFAST FOODS
    # ========================================================

    if food.category == "breakfast":

        return (
            "meal",
            "breakfast"
        )

    # ========================================================
    # EXISTING SNACKS
    # ========================================================

    if food.category == "snack":

        return (
            "snack",
            "morning_snack,evening_snack"
        )

    # ========================================================
    # FALLBACK
    # ========================================================

    return (
        "meal",
        "lunch,dinner"
    )


# ============================================================
# MAIN
# ============================================================

def classify_all_foods():

    db = SessionLocal()

    try:

        foods = db.query(Food).all()

        updated = 0

        role_counts = {}

        for food in foods:

            role, meal_types = classify_food(
                food
            )

            food.food_role = role
            food.meal_types = meal_types

            role_counts[role] = (
                role_counts.get(role, 0)
                + 1
            )

            updated += 1

        db.commit()

        print("=" * 70)
        print("FOOD INTELLIGENCE CLASSIFICATION COMPLETE")
        print("=" * 70)

        print(
            f"Foods classified : {updated}"
        )

        print()
        print("FOOD ROLES:")

        for role, count in sorted(
            role_counts.items()
        ):

            print(
                f"  {role:<15} : {count}"
            )

        print("=" * 70)

    finally:

        db.close()


if __name__ == "__main__":

    classify_all_foods()