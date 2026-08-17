import csv
import io
import urllib.request

from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.food import Food


# ============================================================
# IFCT 2017 MACHINE-READABLE DATA
# ============================================================

IFCT_URL = (
    "https://raw.githubusercontent.com/"
    "nodef/ifct2017/main/compositions/index.csv"
)


# ============================================================
# FOOD GROUP → OUR APPLICATION CATEGORY
# ============================================================

GROUP_CATEGORY_MAP = {

    "Cereals and Millets": "grain",

    "Grain Legumes": "main",

    "Green Leafy Vegetables": "main",

    "Other Vegetables": "main",

    "Fruits": "snack",

    "Roots and Tubers": "main",

    "Condiments and Spices": "main",

    "Nuts and Oil Seeds": "snack",

    "Sugars": "snack",

    "Mushrooms": "main",

    "Miscellaneous Foods": "main",

    "Milk and Milk Products": "snack",

    "Egg and Egg Products": "main",

    "Poultry": "main",

    "Animal Meat": "main",

    "Marine Fish": "main",

    "Marine Shellfish": "main",

    "Marine Mollusks": "main",

    "Fresh Water Fish and Shellfish": "main",

    "Edible Oils and Fats": "main",
}


# ============================================================
# GROCERY GROUP
# ============================================================

GROCERY_CATEGORY_MAP = {

    "Cereals and Millets": "grains",

    "Grain Legumes": "pulses",

    "Green Leafy Vegetables": "vegetables",

    "Other Vegetables": "vegetables",

    "Fruits": "fruits",

    "Roots and Tubers": "vegetables",

    "Condiments and Spices": "spices",

    "Nuts and Oil Seeds": "nuts_seeds",

    "Sugars": "sweeteners",

    "Mushrooms": "vegetables",

    "Miscellaneous Foods": "other",

    "Milk and Milk Products": "dairy",

    "Egg and Egg Products": "eggs",

    "Poultry": "meat",

    "Animal Meat": "meat",

    "Marine Fish": "seafood",

    "Marine Shellfish": "seafood",

    "Marine Mollusks": "seafood",

    "Fresh Water Fish and Shellfish": "seafood",

    "Edible Oils and Fats": "oils",
}


# ============================================================
# HELPERS
# ============================================================

def safe_float(value, default=0.0):
    """
    Convert CSV value into float safely.
    """

    if value is None:
        return default

    value = str(value).strip()

    if not value:
        return default

    try:
        number = float(value)

        if number != number:
            return default

        return number

    except (ValueError, TypeError):
        return default


def clean_name(name):
    """
    Clean IFCT food name.
    """

    if not name:
        return ""

    return (
        name
        .replace("\n", " ")
        .replace("\r", " ")
        .strip()
    )


def is_vegetarian(tags, group):
    """
    IFCT tags contain dietary classification information.
    """

    tags = (tags or "").lower()

    if "veg" in tags:
        return True

    animal_groups = {
        "Egg and Egg Products",
        "Poultry",
        "Animal Meat",
        "Marine Fish",
        "Marine Shellfish",
        "Marine Mollusks",
        "Fresh Water Fish and Shellfish",
    }

    return group not in animal_groups


def is_vegan(group, name):
    """
    Conservative vegan classification.

    Dairy and eggs are not vegan.
    Animal foods are not vegan.
    """

    non_vegan_groups = {
        "Milk and Milk Products",
        "Egg and Egg Products",
        "Poultry",
        "Animal Meat",
        "Marine Fish",
        "Marine Shellfish",
        "Marine Mollusks",
        "Fresh Water Fish and Shellfish",
    }

    if group in non_vegan_groups:
        return False

    name_lower = name.lower()

    animal_words = [
        "milk",
        "curd",
        "yogurt",
        "butter",
        "ghee",
        "paneer",
        "cheese",
        "egg",
        "chicken",
        "mutton",
        "meat",
        "fish",
        "prawn",
        "shrimp",
        "crab",
        "pork",
        "beef",
    ]

    for word in animal_words:
        if word in name_lower:
            return False

    return True


def contains_dairy(group, name):
    """

    """

    if group == "Milk and Milk Products":
        return True

    dairy_words = [
        "milk",
        "curd",
        "yogurt",
        "butter",
        "ghee",
        "paneer",
        "cheese",
        "cream",
    ]

    name_lower = name.lower()

    return any(
        word in name_lower
        for word in dairy_words
    )


def contains_egg(group, name):
    """

    """

    if group == "Egg and Egg Products":
        return True

    return "egg" in name.lower()


def contains_gluten(group, name):
    """

    Conservative gluten classification.
    """

    gluten_words = [
        "wheat",
        "atta",
        "maida",
        "barley",
        "rye",
        "semolina",
        "suji",
        "sooji",
        "bread",
    ]

    name_lower = name.lower()

    return any(
        word in name_lower
        for word in gluten_words
    )


def build_allergens(
    group,
    name,
    dairy,
    egg,
    gluten,
):
    allergens = []

    name_lower = name.lower()

    if dairy:
        allergens.append("milk")

    if egg:
        allergens.append("egg")

    if gluten:
        allergens.append("gluten")

    nut_words = [
        "peanut",
        "groundnut",
        "almond",
        "cashew",
        "walnut",
        "pistachio",
        "nut",
    ]

    if any(
        word in name_lower
        for word in nut_words
    ):
        allergens.append("nuts")

    if group in {
        "Marine Fish",
        "Marine Shellfish",
        "Marine Mollusks",
        "Fresh Water Fish and Shellfish",
    }:
        allergens.append("fish")

    if group == "Marine Shellfish":
        allergens.append("shellfish")

    return ",".join(
        sorted(set(allergens))
    )


def build_tags(
    group,
    vegetarian,
    vegan,
):
    tags = []

    if vegetarian:
        tags.append("vegetarian")

    if vegan:
        tags.append("vegan")

    if group:
        tags.append(
            group.lower()
            .replace(" ", "_")
        )

    return ",".join(tags)


# ============================================================
# DOWNLOAD IFCT DATA
# ============================================================

def download_ifct():

    print("=" * 70)
    print("DOWNLOADING IFCT 2017 FOOD COMPOSITION DATA")
    print("=" * 70)

    print(
        "Source:"
    )

    print(IFCT_URL)

    request = urllib.request.Request(
        IFCT_URL,
        headers={
            "User-Agent": "AI-Diet-Planner/1.0"
        }
    )

    with urllib.request.urlopen(
        request,
        timeout=60
    ) as response:

        raw_data = response.read()

    print(
        f"Downloaded: {len(raw_data):,} bytes"
    )

    return raw_data.decode(
        "utf-8"
    )


# ============================================================
# CONVERT IFCT RECORD
# ============================================================

def convert_food(row):

    name = clean_name(
        row.get("name")
    )

    group = (
        row.get("grup")
        or ""
    ).strip()

    tags = (
        row.get("tags")
        or ""
    ).strip()

    if not name:
        return None

    # --------------------------------------------------------
    # Energy
    #
    # IFCT energy is stored in kJ.
    # Convert to kcal.
    # --------------------------------------------------------

    energy_kj = safe_float(
        row.get("enerc")
    )

    calories = (
        energy_kj / 4.184
    )

    # --------------------------------------------------------
    # Nutrients
    #
    # Values are based on the IFCT composition record.
    # --------------------------------------------------------

    protein = safe_float(
        row.get("protcnt")
    )

    carbohydrates = safe_float(
        row.get("choavldf")
    )

    fat = safe_float(
        row.get("fatce")
    )

    fiber = safe_float(
        row.get("fibtg")
    )

    # --------------------------------------------------------
    # Sugars
    #
    # IFCT provides individual sugars.
    # We sum available mono/disaccharide fields.
    # --------------------------------------------------------

    fructose = safe_float(
        row.get("frus")
    )

    glucose = safe_float(
        row.get("glus")
    )

    sucrose = safe_float(
        row.get("sucs")
    )

    maltose = safe_float(
        row.get("mals")
    )

    lactose = safe_float(
        row.get("lactose")
    )

    sugar = (
        fructose
        + glucose
        + sucrose
        + maltose
        + lactose
    )

    # --------------------------------------------------------
    # Sodium
    #
    # IFCT sodium field.
    # --------------------------------------------------------

    sodium = safe_float(
        row.get("na")
    )

    # --------------------------------------------------------
    # Dietary properties
    # --------------------------------------------------------

    vegetarian = is_vegetarian(
        tags,
        group
    )

    vegan = is_vegan(
        group,
        name
    )

    dairy = contains_dairy(
        group,
        name
    )

    egg = contains_egg(
        group,
        name
    )

    gluten = contains_gluten(
        group,
        name
    )

    allergens = build_allergens(
        group,
        name,
        dairy,
        egg,
        gluten,
    )

    # --------------------------------------------------------
    # Category
    # --------------------------------------------------------

    category = GROUP_CATEGORY_MAP.get(
        group,
        "main"
    )

    grocery_category = (
        GROCERY_CATEGORY_MAP.get(
            group,
            "other"
        )
    )

    # --------------------------------------------------------
    # Grocery information
    #
    # For raw food-composition records, the food itself is
    # the grocery item. Recipes will later provide detailed
    # ingredient quantities.
    # --------------------------------------------------------

    grocery_items = name

    ingredients = name

    # --------------------------------------------------------
    # Serving
    #
    # IFCT values are composition values. We store them as
    # 100 g records to keep calculations consistent.
    # --------------------------------------------------------

    return {
        "name": name,
        "category": category,
        "cuisine": "Indian",

        "serving_size_g": 100,
        "serving_unit": "100g",

        "calories": round(
            calories,
            2
        ),

        "protein_g": round(
            protein,
            2
        ),

        "carbohydrates_g": round(
            carbohydrates,
            2
        ),

        "fat_g": round(
            fat,
            2
        ),

        "fiber_g": round(
            fiber,
            2
        ),

        "sugar_g": round(
            sugar,
            2
        ),

        # Raw IFCT foods are not assumed to contain
        # added sugar.
        "added_sugar_g": 0,

        "sodium_mg": round(
            sodium,
            2
        ),

        "vegetarian": vegetarian,
        "vegan": vegan,

        "contains_dairy": dairy,
        "contains_egg": egg,
        "contains_gluten": gluten,

        "allergens": allergens,

        "tags": build_tags(
            group,
            vegetarian,
            vegan,
        ),

        "ingredients": ingredients,

        "grocery_category": (
            grocery_category
        ),

        "grocery_items": grocery_items,
    }


# ============================================================
# INSERT INTO DATABASE
# ============================================================

def import_foods():

    csv_text = download_ifct()

    reader = csv.DictReader(
        io.StringIO(csv_text)
    )

    db: Session = SessionLocal()

    try:

        existing_names = {
            food.name.strip().lower()
            for food in db.query(Food).all()
        }

        added = 0
        skipped = 0
        invalid = 0

        for row in reader:

            try:

                food_data = convert_food(
                    row
                )

                if not food_data:
                    invalid += 1
                    continue

                name_key = (
                    food_data["name"]
                    .strip()
                    .lower()
                )

                # --------------------------------------------
                # Duplicate protection
                # --------------------------------------------

                if name_key in existing_names:

                    skipped += 1
                    continue

                food = Food(
                    **food_data
                )

                db.add(food)

                existing_names.add(
                    name_key
                )

                added += 1

                # Commit in batches.
                if added % 50 == 0:

                    db.commit()

                    print(
                        f"Imported {added} new foods..."
                    )

            except Exception as error:

                invalid += 1

                print(
                    "SKIPPED INVALID RECORD:"
                )

                print(
                    row.get("name")
                )

                print(
                    str(error)
                )

        db.commit()

        total_records = (
            db.query(Food).count()
        )

        print()
        print("=" * 70)
        print("IFCT FOOD DATABASE IMPORT COMPLETE")
        print("=" * 70)

        print(
            f"Foods added       : {added}"
        )

        print(
            f"Foods skipped     : {skipped}"
        )

        print(
            f"Invalid records   : {invalid}"
        )

        print(
            f"Total DB records  : {total_records}"
        )

        print("=" * 70)

    finally:

        db.close()


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    import_foods()