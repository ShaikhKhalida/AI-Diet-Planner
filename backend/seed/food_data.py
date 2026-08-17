from app.database import SessionLocal
from app.models.food import Food


FOODS = [

    # =========================================================
    # BREAKFAST
    # =========================================================

    {
        "name": "Vegetable Poha",
        "category": "breakfast",
        "cuisine": "Indian",
        "serving_size_g": 200,
        "calories": 250,
        "protein_g": 6,
        "carbohydrates_g": 42,
        "fat_g": 7,
        "fiber_g": 4,
        "sugar_g": 3,
        "added_sugar_g": 0,
        "sodium_mg": 350,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "breakfast,indian,vegetarian,vegan"
    },

    {
        "name": "Vegetable Upma",
        "category": "breakfast",
        "cuisine": "Indian",
        "serving_size_g": 200,
        "calories": 280,
        "protein_g": 7,
        "carbohydrates_g": 45,
        "fat_g": 8,
        "fiber_g": 5,
        "sugar_g": 4,
        "added_sugar_g": 0,
        "sodium_mg": 380,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": True,
        "allergens": "gluten",
        "tags": "breakfast,indian,vegetarian,vegan"
    },

    {
        "name": "Idli",
        "category": "breakfast",
        "cuisine": "Indian",
        "serving_size_g": 120,
        "calories": 150,
        "protein_g": 5,
        "carbohydrates_g": 30,
        "fat_g": 1,
        "fiber_g": 2,
        "sugar_g": 1,
        "added_sugar_g": 0,
        "sodium_mg": 250,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "breakfast,south_indian,vegetarian,vegan"
    },

    {
        "name": "Masala Dosa",
        "category": "breakfast",
        "cuisine": "Indian",
        "serving_size_g": 180,
        "calories": 350,
        "protein_g": 7,
        "carbohydrates_g": 55,
        "fat_g": 11,
        "fiber_g": 4,
        "sugar_g": 2,
        "added_sugar_g": 0,
        "sodium_mg": 500,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "breakfast,south_indian,vegetarian,vegan"
    },

    {
        "name": "Besan Chilla",
        "category": "breakfast",
        "cuisine": "Indian",
        "serving_size_g": 150,
        "calories": 240,
        "protein_g": 11,
        "carbohydrates_g": 28,
        "fat_g": 9,
        "fiber_g": 6,
        "sugar_g": 3,
        "added_sugar_g": 0,
        "sodium_mg": 300,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "breakfast,high_protein,vegetarian,vegan"
    },

    {
        "name": "Moong Dal Chilla",
        "category": "breakfast",
        "cuisine": "Indian",
        "serving_size_g": 160,
        "calories": 230,
        "protein_g": 14,
        "carbohydrates_g": 32,
        "fat_g": 5,
        "fiber_g": 7,
        "sugar_g": 2,
        "added_sugar_g": 0,
        "sodium_mg": 280,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "breakfast,high_protein,vegetarian,vegan"
    },

    {
        "name": "Oats Vegetable Bowl",
        "category": "breakfast",
        "cuisine": "Indian",
        "serving_size_g": 250,
        "calories": 300,
        "protein_g": 10,
        "carbohydrates_g": 45,
        "fat_g": 8,
        "fiber_g": 7,
        "sugar_g": 4,
        "added_sugar_g": 0,
        "sodium_mg": 320,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": True,
        "allergens": "gluten",
        "tags": "breakfast,high_fiber,vegetarian,vegan"
    },

    {
        "name": "Egg Bhurji",
        "category": "breakfast",
        "cuisine": "Indian",
        "serving_size_g": 150,
        "calories": 240,
        "protein_g": 17,
        "carbohydrates_g": 7,
        "fat_g": 16,
        "fiber_g": 2,
        "sugar_g": 3,
        "added_sugar_g": 0,
        "sodium_mg": 400,
        "vegetarian": False,
        "vegan": False,
        "contains_dairy": False,
        "contains_egg": True,
        "contains_gluten": False,
        "allergens": "egg",
        "tags": "breakfast,high_protein,egg"
    },

    # =========================================================
    # MORNING / EVENING SNACKS
    # =========================================================

    {
        "name": "Apple",
        "category": "snack",
        "cuisine": "Indian",
        "serving_size_g": 150,
        "calories": 78,
        "protein_g": 0.4,
        "carbohydrates_g": 21,
        "fat_g": 0.3,
        "fiber_g": 3.6,
        "sugar_g": 15,
        "added_sugar_g": 0,
        "sodium_mg": 2,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "snack,fruit,vegetarian,vegan"
    },

    {
        "name": "Guava",
        "category": "snack",
        "cuisine": "Indian",
        "serving_size_g": 150,
        "calories": 102,
        "protein_g": 4,
        "carbohydrates_g": 22,
        "fat_g": 1.4,
        "fiber_g": 8,
        "sugar_g": 9,
        "added_sugar_g": 0,
        "sodium_mg": 4,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "snack,fruit,high_fiber,vegetarian,vegan"
    },

    {
        "name": "Orange",
        "category": "snack",
        "cuisine": "Indian",
        "serving_size_g": 150,
        "calories": 70,
        "protein_g": 1.4,
        "carbohydrates_g": 18,
        "fat_g": 0.2,
        "fiber_g": 3.5,
        "sugar_g": 14,
        "added_sugar_g": 0,
        "sodium_mg": 0,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "snack,fruit,vegetarian,vegan"
    },

    {
        "name": "Banana",
        "category": "snack",
        "cuisine": "Indian",
        "serving_size_g": 120,
        "calories": 105,
        "protein_g": 1.3,
        "carbohydrates_g": 27,
        "fat_g": 0.4,
        "fiber_g": 3.1,
        "sugar_g": 14,
        "added_sugar_g": 0,
        "sodium_mg": 1,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "snack,fruit,vegetarian,vegan"
    },

    {
        "name": "Almonds",
        "category": "snack",
        "cuisine": "Indian",
        "serving_size_g": 30,
        "calories": 174,
        "protein_g": 6.4,
        "carbohydrates_g": 6.5,
        "fat_g": 15,
        "fiber_g": 3.7,
        "sugar_g": 1.3,
        "added_sugar_g": 0,
        "sodium_mg": 1,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "tree_nut",
        "tags": "snack,nuts,high_protein,vegetarian,vegan"
    },

    {
        "name": "Roasted Chana",
        "category": "snack",
        "cuisine": "Indian",
        "serving_size_g": 40,
        "calories": 150,
        "protein_g": 8,
        "carbohydrates_g": 24,
        "fat_g": 2.5,
        "fiber_g": 6,
        "sugar_g": 3,
        "added_sugar_g": 0,
        "sodium_mg": 120,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "snack,legume,high_protein,vegetarian,vegan"
    },

    {
        "name": "Plain Curd",
        "category": "snack",
        "cuisine": "Indian",
        "serving_size_g": 150,
        "calories": 90,
        "protein_g": 5,
        "carbohydrates_g": 7,
        "fat_g": 4,
        "fiber_g": 0,
        "sugar_g": 6,
        "added_sugar_g": 0,
        "sodium_mg": 70,
        "vegetarian": True,
        "vegan": False,
        "contains_dairy": True,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "milk",
        "tags": "snack,dairy,vegetarian"
    },

    # =========================================================
    # LUNCH / DINNER
    # =========================================================

    {
        "name": "Dal Tadka",
        "category": "main",
        "cuisine": "Indian",
        "serving_size_g": 200,
        "calories": 220,
        "protein_g": 11,
        "carbohydrates_g": 28,
        "fat_g": 7,
        "fiber_g": 8,
        "sugar_g": 3,
        "added_sugar_g": 0,
        "sodium_mg": 500,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "lunch,dinner,dal,high_fiber,vegetarian,vegan"
    },

    {
        "name": "Rajma",
        "category": "main",
        "cuisine": "Indian",
        "serving_size_g": 200,
        "calories": 240,
        "protein_g": 13,
        "carbohydrates_g": 35,
        "fat_g": 5,
        "fiber_g": 9,
        "sugar_g": 4,
        "added_sugar_g": 0,
        "sodium_mg": 450,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "lunch,dinner,legume,high_fiber,vegetarian,vegan"
    },

    {
        "name": "Chole",
        "category": "main",
        "cuisine": "Indian",
        "serving_size_g": 200,
        "calories": 260,
        "protein_g": 13,
        "carbohydrates_g": 38,
        "fat_g": 7,
        "fiber_g": 10,
        "sugar_g": 5,
        "added_sugar_g": 0,
        "sodium_mg": 480,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "lunch,dinner,legume,high_fiber,vegetarian,vegan"
    },

    {
        "name": "Mixed Vegetable Sabzi",
        "category": "main",
        "cuisine": "Indian",
        "serving_size_g": 200,
        "calories": 170,
        "protein_g": 5,
        "carbohydrates_g": 22,
        "fat_g": 7,
        "fiber_g": 7,
        "sugar_g": 6,
        "added_sugar_g": 0,
        "sodium_mg": 350,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "lunch,dinner,vegetables,high_fiber,vegetarian,vegan"
    },

    {
        "name": "Palak Paneer",
        "category": "main",
        "cuisine": "Indian",
        "serving_size_g": 200,
        "calories": 300,
        "protein_g": 17,
        "carbohydrates_g": 12,
        "fat_g": 20,
        "fiber_g": 4,
        "sugar_g": 4,
        "added_sugar_g": 0,
        "sodium_mg": 450,
        "vegetarian": True,
        "vegan": False,
        "contains_dairy": True,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "milk",
        "tags": "lunch,dinner,high_protein,vegetarian"
    },

    {
        "name": "Paneer Tikka",
        "category": "main",
        "cuisine": "Indian",
        "serving_size_g": 180,
        "calories": 310,
        "protein_g": 24,
        "carbohydrates_g": 10,
        "fat_g": 20,
        "fiber_g": 3,
        "sugar_g": 4,
        "added_sugar_g": 0,
        "sodium_mg": 500,
        "vegetarian": True,
        "vegan": False,
        "contains_dairy": True,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "milk",
        "tags": "lunch,dinner,high_protein,vegetarian"
    },

    {
        "name": "Grilled Chicken",
        "category": "main",
        "cuisine": "Indian",
        "serving_size_g": 150,
        "calories": 250,
        "protein_g": 42,
        "carbohydrates_g": 0,
        "fat_g": 8,
        "fiber_g": 0,
        "sugar_g": 0,
        "added_sugar_g": 0,
        "sodium_mg": 250,
        "vegetarian": False,
        "vegan": False,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "lunch,dinner,high_protein,non_vegetarian"
    },

    {
        "name": "Chicken Curry",
        "category": "main",
        "cuisine": "Indian",
        "serving_size_g": 200,
        "calories": 320,
        "protein_g": 30,
        "carbohydrates_g": 8,
        "fat_g": 19,
        "fiber_g": 2,
        "sugar_g": 4,
        "added_sugar_g": 0,
        "sodium_mg": 520,
        "vegetarian": False,
        "vegan": False,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "lunch,dinner,high_protein,non_vegetarian"
    },

    {
        "name": "Brown Rice",
        "category": "grain",
        "cuisine": "Indian",
        "serving_size_g": 150,
        "calories": 170,
        "protein_g": 4,
        "carbohydrates_g": 35,
        "fat_g": 1.5,
        "fiber_g": 2.5,
        "sugar_g": 0.5,
        "added_sugar_g": 0,
        "sodium_mg": 5,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "lunch,dinner,grain,vegetarian,vegan"
    },

    {
        "name": "Roti",
        "category": "grain",
        "cuisine": "Indian",
        "serving_size_g": 40,
        "calories": 110,
        "protein_g": 3.5,
        "carbohydrates_g": 22,
        "fat_g": 1,
        "fiber_g": 3,
        "sugar_g": 1,
        "added_sugar_g": 0,
        "sodium_mg": 120,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": True,
        "allergens": "gluten",
        "tags": "lunch,dinner,grain,vegetarian,vegan"
    },

    {
        "name": "Quinoa",
        "category": "grain",
        "cuisine": "Indian",
        "serving_size_g": 150,
        "calories": 180,
        "protein_g": 6.5,
        "carbohydrates_g": 32,
        "fat_g": 3,
        "fiber_g": 4,
        "sugar_g": 1,
        "added_sugar_g": 0,
        "sodium_mg": 10,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "lunch,dinner,grain,high_protein,vegetarian,vegan"
    },

    # =========================================================
    # SALADS / VEGETABLES
    # =========================================================

    {
        "name": "Indian Cucumber Salad",
        "category": "salad",
        "cuisine": "Indian",
        "serving_size_g": 150,
        "calories": 55,
        "protein_g": 2,
        "carbohydrates_g": 10,
        "fat_g": 1,
        "fiber_g": 2,
        "sugar_g": 4,
        "added_sugar_g": 0,
        "sodium_mg": 120,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "salad,vegetables,vegetarian,vegan"
    },

    {
        "name": "Sprouts Salad",
        "category": "salad",
        "cuisine": "Indian",
        "serving_size_g": 180,
        "calories": 140,
        "protein_g": 9,
        "carbohydrates_g": 22,
        "fat_g": 2,
        "fiber_g": 6,
        "sugar_g": 5,
        "added_sugar_g": 0,
        "sodium_mg": 150,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "salad,high_protein,high_fiber,vegetarian,vegan"
    },

    # =========================================================
    # BEVERAGES
    # =========================================================

    {
        "name": "Unsweetened Buttermilk",
        "category": "beverage",
        "cuisine": "Indian",
        "serving_size_g": 250,
        "calories": 70,
        "protein_g": 4,
        "carbohydrates_g": 6,
        "fat_g": 3,
        "fiber_g": 0,
        "sugar_g": 5,
        "added_sugar_g": 0,
        "sodium_mg": 250,
        "vegetarian": True,
        "vegan": False,
        "contains_dairy": True,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "milk",
        "tags": "beverage,low_calorie,vegetarian"
    },

    {
        "name": "Green Tea",
        "category": "beverage",
        "cuisine": "Indian",
        "serving_size_g": 250,
        "calories": 2,
        "protein_g": 0,
        "carbohydrates_g": 0,
        "fat_g": 0,
        "fiber_g": 0,
        "sugar_g": 0,
        "added_sugar_g": 0,
        "sodium_mg": 2,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "beverage,low_calorie,vegetarian,vegan"
    },

    {
        "name": "Sugary Soft Drink",
        "category": "beverage",
        "cuisine": "Indian",
        "serving_size_g": 330,
        "calories": 139,
        "protein_g": 0,
        "carbohydrates_g": 35,
        "fat_g": 0,
        "fiber_g": 0,
        "sugar_g": 35,
        "added_sugar_g": 35,
        "sodium_mg": 20,
        "vegetarian": True,
        "vegan": True,
        "contains_dairy": False,
        "contains_egg": False,
        "contains_gluten": False,
        "allergens": "",
        "tags": "beverage,sugary,added_sugar,vegetarian,vegan"
    },
]


def seed_foods():
    db = SessionLocal()

    try:
        added = 0
        skipped = 0

        for food_data in FOODS:

            existing = (
                db.query(Food)
                .filter(Food.name == food_data["name"])
                .first()
            )

            if existing:
                skipped += 1
                continue

            food = Food(**food_data)

            db.add(food)
            added += 1

        db.commit()

        print("=" * 60)
        print("FOOD DATABASE SEED COMPLETE")
        print("=" * 60)
        print(f"Foods added   : {added}")
        print(f"Foods skipped : {skipped}")
        print(f"Total records : {db.query(Food).count()}")
        print("=" * 60)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_foods()