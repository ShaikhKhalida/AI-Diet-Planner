from typing import Dict, List, Any, Tuple

from sqlalchemy.orm import Session

from app.models.food import Food
from app.models.profile import HealthProfile
from app.nutrition.calculator import calculate_nutrition_profile
from app.safety.validator import validate_food
from app.routes.foods import (
    food_matches_allergies,
    food_matches_diet,
    food_matches_medical_safety,
)


# ============================================================
# 7-DAY PLANNER CONFIGURATION
# ============================================================

DAY_NAMES = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


MEAL_CALORIE_PERCENTAGES = {
    "breakfast": 0.25,
    "morning_snack": 0.10,
    "lunch": 0.30,
    "evening_snack": 0.10,
    "dinner": 0.25,
}


# ============================================================
# STANDARD PORTIONS
#
# Imported IFCT foods are stored per 100g.
# Existing recipe-style foods use their original serving_size_g.
#
# These are starting portions. The planner adjusts them toward
# the user's calorie and macro targets.
# ============================================================

ROLE_PORTIONS = {
    "protein": [
        75,
        100,
        125,
        150,
    ],

    "grain": [
        75,
        100,
        125,
        150,
    ],

    "fruit": [
        75,
        100,
        150,
        200,
    ],

    "nuts_seeds": [
        15,
        20,
        25,
        30,
    ],

    "dairy": [
        75,
        100,
        150,
        200,
    ],

    "beverage": [
        150,
        200,
        250,
    ],

    "meal": [
        100,
        150,
        200,
        250,
    ],

    "snack": [
        50,
        75,
        100,
        125,
    ],

    "vegetable": [
        75,
        100,
        150,
        200,
    ],

    "other": [
        75,
        100,
        150,
    ],
}


# ============================================================
# MEAL COMPOSITION
# ============================================================

MEAL_ROLES = {
    "breakfast": [
        ["meal", "grain", "protein"],
        ["grain", "protein"],
        ["grain", "dairy", "fruit"],
        ["protein", "grain", "fruit"],
    ],

    "morning_snack": [
        ["fruit"],
        ["nuts_seeds"],
        ["dairy"],
        ["fruit", "nuts_seeds"],
        ["beverage"],
    ],

    "lunch": [
        ["protein", "grain", "vegetable"],
        ["protein", "grain", "vegetable", "dairy"],
        ["protein", "grain", "vegetable"],
    ],

    "evening_snack": [
        ["fruit"],
        ["nuts_seeds"],
        ["dairy"],
        ["fruit", "nuts_seeds"],
        ["beverage"],
    ],

    "dinner": [
        ["protein", "grain", "vegetable"],
        ["protein", "grain", "vegetable", "dairy"],
        ["protein", "grain", "vegetable"],
    ],
}


# ============================================================
# TEXT HELPERS
# ============================================================

def normalize_text(
    value: str | None
) -> str:

    if not value:
        return ""

    return value.strip().lower()


# ============================================================
# ALLERGY / DIET / SAFETY FILTERING
# ============================================================

def get_safe_foods(
    db: Session,
    profile: HealthProfile,
) -> List[Food]:

    foods = db.query(Food).all()

    safe_foods = []

    allergies = []

    if profile.allergies:

        allergies = [
            item.strip().lower()
            for item in profile.allergies.split(",")
            if item.strip()
        ]

    for food in foods:

        # ----------------------------------------------------
        # Diet
        # ----------------------------------------------------

        if not food_matches_diet(
            food,
            profile.diet_type
        ):
            continue

        # ----------------------------------------------------
        # Allergies
        # ----------------------------------------------------

        if not food_matches_allergies(
            food,
            allergies
        ):
            continue

        # ----------------------------------------------------
        # Database medical safety
        # ----------------------------------------------------

        database_safe, _ = (
            food_matches_medical_safety(
                food,
                profile
            )
        )

        if not database_safe:
            continue

        # ----------------------------------------------------
        # Existing safety validator
        # ----------------------------------------------------

        validation = validate_food(
            food.name,
            profile
        )

        if not validation["safe"]:
            continue

        safe_foods.append(food)

    return safe_foods


# ============================================================
# FOOD ROLE
# ============================================================

def get_food_role(
    food: Food
) -> str:

    # Prefer an explicitly stored role when it is one of the
    # planner's supported canonical roles.
    role = normalize_text(
        getattr(food, "food_role", "")
    )

    canonical_roles = {
        "protein",
        "grain",
        "vegetable",
        "fruit",
        "nuts_seeds",
        "dairy",
        "beverage",
        "meal",
        "snack",
        "other",
    }

    role_aliases = {
        "protein_source": "protein",
        "protein food": "protein",
        "meat": "protein",
        "meat_fish_egg": "protein",
        "animal_protein": "protein",
        "plant_protein": "protein",

        "cereal": "grain",
        "cereals": "grain",
        "cereal_grain": "grain",
        "grains": "grain",
        "starch": "grain",
        "carb": "grain",

        "vegetables": "vegetable",
        "veg": "vegetable",
        "leafy_vegetable": "vegetable",

        "fruits": "fruit",

        "nuts": "nuts_seeds",
        "seeds": "nuts_seeds",
        "nuts and seeds": "nuts_seeds",

        "milk": "dairy",
        "dairy_product": "dairy",

        "drink": "beverage",
        "drinks": "beverage",
        "beverages": "beverage",

        "main": "meal",
        "main_course": "meal",
        "recipe": "meal",

        "snacks": "snack",
        "snack_food": "snack",
    }

    if role in canonical_roles:
        return role

    if role in role_aliases:
        return role_aliases[role]

    # Infer the role from all useful text fields. This is
    # intentionally broad because the database may contain
    # imported foods with different category/tag wording.
    text = " ".join([
        str(getattr(food, "name", "") or ""),
        str(getattr(food, "category", "") or ""),
        str(getattr(food, "tags", "") or ""),
        str(getattr(food, "ingredients", "") or ""),
    ]).lower()

    protein_words = [
        "chicken", "mutton", "lamb", "fish", "prawn",
        "shrimp", "egg", "paneer", "tofu", "soy",
        "dal", "dhal", "lentil", "chickpea", "chana",
        "rajma", "meat", "beef", "pork", "tuna",
        "protein",
    ]

    if any(word in text for word in protein_words):
        return "protein"

    dairy_words = [
        "milk", "curd", "yogurt", "yoghurt", "dahi",
        "cheese", "buttermilk", "lassi", "kefir",
    ]

    if any(word in text for word in dairy_words):
        return "dairy"

    fruit_words = [
        "banana", "apple", "orange", "mango", "papaya",
        "guava", "grapes", "watermelon", "melon",
        "pineapple", "fruit", "berries", "berry",
        "pomegranate", "kiwi",
    ]

    if any(word in text for word in fruit_words):
        return "fruit"

    nut_words = [
        "almond", "cashew", "walnut", "peanut",
        "pistachio", "pecan", "hazelnut", "seed",
        "nuts", "nut",
    ]

    if any(word in text for word in nut_words):
        return "nuts_seeds"

    grain_words = [
        "rice", "roti", "chapati", "bread", "oat",
        "oats", "wheat", "poha", "upma", "dosa",
        "idli", "paratha", "cereal", "grain",
        "quinoa", "pasta", "noodle", "millet",
        "ragi", "jowar", "bajra",
    ]

    if any(word in text for word in grain_words):
        return "grain"

    vegetable_words = [
        "vegetable", "sabzi", "spinach", "palak",
        "carrot", "peas", "beans", "broccoli",
        "cauliflower", "potato", "tomato", "cabbage",
        "brinjal", "eggplant", "okra", "bhindi",
        "cucumber", "capsicum", "beetroot",
    ]

    if any(word in text for word in vegetable_words):
        return "vegetable"

    beverage_words = [
        "juice", "smoothie", "tea", "coffee", "drink",
        "beverage", "shake", "water", "milkshake",
    ]

    if any(word in text for word in beverage_words):
        return "beverage"

    return "other"


# ============================================================
# MEAL TYPE MATCHING
# ============================================================

def food_can_be_used_for_meal(
    food: Food,
    meal_type: str
) -> bool:

    meal_type = normalize_text(meal_type)

    meal_types = normalize_text(
        getattr(food, "meal_types", "")
    )

    if meal_types:
        allowed = {
            normalize_text(item)
            for item in meal_types.split(",")
            if item.strip()
        }

        aliases = {
            "morning_snack": {"morning_snack", "morning snack", "snack"},
            "evening_snack": {"evening_snack", "evening snack", "snack"},
            "breakfast": {"breakfast"},
            "lunch": {"lunch"},
            "dinner": {"dinner"},
        }

        accepted = aliases.get(
            meal_type,
            {meal_type}
        )

        if allowed.intersection(accepted):
            return True

        # Do not reject solely because an imported record has
        # an incomplete meal_types value. Continue to role logic.

    role = get_food_role(food)

    allowed_roles = {
        "breakfast": {
            "protein", "grain", "dairy", "fruit",
            "nuts_seeds", "beverage", "meal",
            "snack", "vegetable", "other",
        },

        "morning_snack": {
            "fruit", "nuts_seeds", "dairy",
            "beverage", "snack", "protein",
            "grain", "other",
        },

        "lunch": {
            "protein", "grain", "vegetable",
            "dairy", "meal", "other",
        },

        "evening_snack": {
            "fruit", "nuts_seeds", "dairy",
            "beverage", "snack", "protein",
            "grain", "other",
        },

        "dinner": {
            "protein", "grain", "vegetable",
            "dairy", "meal", "other",
        },
    }

    return role in allowed_roles.get(
        meal_type,
        {"other"}
    )


# ============================================================
# ROLE POOL
# ============================================================

def get_role_foods(
    foods: List[Food],
    role: str,
    meal_type: str,
) -> List[Food]:

    role = normalize_text(role)

    # First try exact canonical role matching.
    exact = [
        food
        for food in foods
        if get_food_role(food) == role
        and food_can_be_used_for_meal(food, meal_type)
    ]

    if exact:
        return exact

    # If a role has no exact matches, use a safe fallback
    # category for the requested role. This prevents one
    # missing intelligence tag from producing an empty meal.
    fallback_roles = {
        "meal": {
            "protein", "grain", "vegetable",
            "dairy", "other"
        },

        "grain": {
            "grain", "meal", "other"
        },

        "protein": {
            "protein", "dairy", "meal", "other"
        },

        "vegetable": {
            "vegetable", "other"
        },

        "fruit": {
            "fruit"
        },

        "nuts_seeds": {
            "nuts_seeds"
        },

        "dairy": {
            "dairy"
        },

        "beverage": {
            "beverage", "dairy"
        },

        "snack": {
            "snack", "fruit", "nuts_seeds",
            "dairy", "beverage", "other"
        },

        "other": {
            "other"
        },
    }

    allowed = fallback_roles.get(
        role,
        {role}
    )

    fallback = [
        food
        for food in foods
        if get_food_role(food) in allowed
        and food_can_be_used_for_meal(food, meal_type)
    ]

    if fallback:
        return fallback

    # Last-resort fallback for imported databases:
    # if the food is safe and has nutrition values, allow it
    # for the requested role. The combination scorer will still
    # select based on calories/protein.
    return [
        food
        for food in foods
        if (
            getattr(food, "calories", 0) is not None
            and getattr(food, "protein_g", 0) is not None
            and getattr(food, "serving_size_g", 0) is not None
        )
    ]

# ============================================================
# NUTRITION SCALING
# ============================================================

def nutrition_basis_factor(
    food: Food,
    grams: float
) -> float:
    """
    Calculate how much the food nutrition should be scaled.

    IFCT imported records:
        serving_unit = 100g

    Existing recipe-style foods:
        serving_unit = serving
        serving_size_g = original serving size
    """

    serving_unit = normalize_text(
        getattr(
            food,
            "serving_unit",
            "serving"
        )
    )

    if serving_unit in {
        "100g",
        "100 g",
        "100grams",
        "100 grams",
    }:

        return grams / 100.0

    serving_size = (
        food.serving_size_g
        or 100
    )

    if serving_size <= 0:
        serving_size = 100

    return grams / serving_size


def scaled_nutrition(
    food: Food,
    grams: float
) -> Dict[str, float]:

    factor = nutrition_basis_factor(
        food,
        grams
    )

    return {
        "calories": (
            food.calories * factor
        ),

        "protein_g": (
            food.protein_g * factor
        ),

        "carbohydrates_g": (
            food.carbohydrates_g * factor
        ),

        "fat_g": (
            food.fat_g * factor
        ),

        "fiber_g": (
            food.fiber_g * factor
        ),

        "sugar_g": (
            food.sugar_g * factor
        ),

        "added_sugar_g": (
            food.added_sugar_g * factor
        ),

        "sodium_mg": (
            food.sodium_mg * factor
        ),
    }


# ============================================================
# FOOD SCORE
# ============================================================

def food_base_score(
    food: Food,
    profile: HealthProfile,
    usage_count: int,
    recent_count: int,
    meal_usage_count: int,
) -> float:

    score = 0.0

    # --------------------------------------------------------
    # Variety
    # --------------------------------------------------------

    score += usage_count * 30

    score += recent_count * 80

    score += meal_usage_count * 120

    # --------------------------------------------------------
    # Fiber
    # --------------------------------------------------------

    if food.fiber_g >= 4:
        score -= 8

    if food.fiber_g >= 7:
        score -= 4

    # --------------------------------------------------------
    # Diabetes
    # --------------------------------------------------------

    if profile.has_diabetes:

        score += (
            food.added_sugar_g * 10
        )

        score += (
            food.sugar_g * 0.5
        )

    # --------------------------------------------------------
    # Hypertension
    # --------------------------------------------------------

    if profile.has_hypertension:

        score += (
            food.sodium_mg / 100
        )

    return score

# ============================================================
# CANDIDATE RANKING
# ============================================================

def rank_role_candidates(
    foods: List[Food],
    role: str,
    meal_type: str,
    profile: HealthProfile,
    usage_counts: Dict[int, int],
    recent_ids: List[int],
    meal_usage_counts: Dict[str, Dict[int, int]],
    limit: int = 15,
) -> List[Food]:
    """
    Rank foods with variety handled BEFORE the candidate limit.

    IMPORTANT:
    - Foods used recently are strongly avoided.
    - The full suitable food pool is examined BEFORE slicing.
    - This prevents the old top-12 problem.
    """

    candidates = get_role_foods(
        foods,
        role,
        meal_type
    )

    if not candidates:
        return []

    recent_set = set(recent_ids)

    # --------------------------------------------------------
    # FIRST: prefer foods NOT used recently
    # --------------------------------------------------------

    fresh_candidates = [
        food
        for food in candidates
        if food.id not in recent_set
    ]

    # If enough fresh foods exist, use ONLY fresh foods.
    # Otherwise use the complete safe pool so the planner
    # doesn't produce empty meals unnecessarily.
    if len(fresh_candidates) >= min(limit, 5):
        candidates = fresh_candidates
    else:
        candidates = candidates

    # --------------------------------------------------------
    # Rank AFTER freshness filtering
    # --------------------------------------------------------

    ranked = sorted(
        candidates,
        key=lambda food: (
            food_base_score(
                food=food,
                profile=profile,
                usage_count=usage_counts.get(
                    food.id,
                    0
                ),
                recent_count=(
                    1
                    if food.id in recent_set
                    else 0
                ),
                meal_usage_count=(
                    meal_usage_counts
                    .get(meal_type, {})
                    .get(food.id, 0)
                ),
            ),
            # deterministic secondary rotation
            food.id,
        )
    )

    return ranked[:limit]


# ============================================================
# PORTION OPTIONS
# ============================================================

def get_portion_options(
    food: Food
) -> List[float]:

    role = get_food_role(
        food
    )

    portions = ROLE_PORTIONS.get(
        role,
        ROLE_PORTIONS["other"]
    )

    # Keep portions realistic relative to original
    # serving-style foods.

    return portions


# ============================================================
# COMBINATION NUTRITION
# ============================================================

def calculate_combination(
    components: List[Tuple[Food, float]]
) -> Dict[str, float]:

    totals = {
        "calories": 0.0,
        "protein_g": 0.0,
        "carbohydrates_g": 0.0,
        "fat_g": 0.0,
        "fiber_g": 0.0,
        "sugar_g": 0.0,
        "added_sugar_g": 0.0,
        "sodium_mg": 0.0,
    }

    for food, grams in components:

        nutrition = scaled_nutrition(
            food,
            grams
        )

        for key in totals:

            totals[key] += (
                nutrition[key]
            )

    return totals


# ============================================================
# COMBINATION SCORE
# ============================================================

def combination_score(
    components: List[Tuple[Food, float]],
    target_calories: float,
    target_protein: float,
    profile: HealthProfile,
    usage_counts: Dict[int, int],
    recent_ids: List[int],
    meal_type: str,
    meal_usage_counts: Dict[str, Dict[int, int]],
) -> float:

    nutrition = calculate_combination(
        components
    )

    calories_difference = abs(
        nutrition["calories"]
        - target_calories
    )

    protein_difference = abs(
        nutrition["protein_g"]
        - target_protein
    )

    score = (
        calories_difference
        + protein_difference * 8
    )

    # --------------------------------------------------------
    # Fiber preference
    # --------------------------------------------------------

    if nutrition["fiber_g"] >= 4:
        score -= 10

    if nutrition["fiber_g"] >= 7:
        score -= 5

    # --------------------------------------------------------
    # Diabetes
    # --------------------------------------------------------

    if profile.has_diabetes:

        score += (
            nutrition["added_sugar_g"]
            * 15
        )

        score += (
            nutrition["sugar_g"]
            * 0.5
        )

    # --------------------------------------------------------
    # Hypertension
    # --------------------------------------------------------

    if profile.has_hypertension:

        score += (
            nutrition["sodium_mg"]
            / 100
        )

    # --------------------------------------------------------
    # Variety
    # --------------------------------------------------------

    recent_set = set(
        recent_ids
    )

    for food, _ in components:

        score += (
            usage_counts.get(
                food.id,
                0
            ) * 35
        )

        if food.id in recent_set:
            score += 80

        score += (
            meal_usage_counts
            .get(meal_type, {})
            .get(food.id, 0)
            * 120
        )

    return score

# ============================================================
# FIND BEST COMBINATION
# ============================================================

def find_best_combination(
    foods: List[Food],
    roles: List[str],
    meal_type: str,
    target_calories: float,
    target_protein: float,
    profile: HealthProfile,
    usage_counts: Dict[int, int],
    recent_ids: List[int],
    meal_usage_counts: Dict[str, Dict[int, int]],
    daily_used_ids: set,
) -> List[Tuple[Food, float]]:
    """
    Build a meal while prioritizing:
    1. Safe foods
    2. Foods not already used today
    3. Foods not recently used
    4. Different foods inside the same meal
    5. Nutrition target

    Important:
    If one exact role has no fresh food, the planner does NOT
    abandon the entire meal. It tries a compatible fallback role.
    """

    print("\n================ DIET DEBUG ================")
    print("MEAL TYPE:", meal_type)
    print("ROLES:", roles)
    print("TOTAL SAFE FOODS:", len(foods))
    print("USED TODAY:", sorted(daily_used_ids))

    recent_set = set(recent_ids)

    # ------------------------------------------------------------
    # Build a candidate pool for every requested role
    # ------------------------------------------------------------

    role_candidates: Dict[str, List[Food]] = {}

    for role in roles:

        all_candidates = get_role_foods(
            foods,
            role,
            meal_type,
        )

        if not all_candidates:
            print(
                "NO CANDIDATES FOR ROLE:",
                role,
                "| MEAL:",
                meal_type,
            )
            continue

        # First preference: never-used-today foods
        fresh_today = [
            food
            for food in all_candidates
            if food.id not in daily_used_ids
        ]

        # Second preference: foods not recently used
        fresh_recent = [
            food
            for food in fresh_today
            if food.id not in recent_set
        ]

        if fresh_recent:
            candidates = fresh_recent
        elif fresh_today:
            candidates = fresh_today
        else:
            # Do NOT immediately kill the meal.
            # We keep the role candidates available as a last resort.
            candidates = [
                food
                for food in all_candidates
                if food.id not in daily_used_ids
            ]

        # Rank after freshness filtering
        ranked = sorted(
            candidates,
            key=lambda food: (
                food_base_score(
                    food=food,
                    profile=profile,
                    usage_count=usage_counts.get(
                        food.id,
                        0,
                    ),
                    recent_count=(
                        1
                        if food.id in recent_set
                        else 0
                    ),
                    meal_usage_count=(
                        meal_usage_counts
                        .get(meal_type, {})
                        .get(food.id, 0)
                    ),
                ),
                food.id,
            ),
        )

        role_candidates[role] = ranked[:30]

        print(
            "ROLE:",
            role,
            "| TOTAL:",
            len(all_candidates),
            "| FRESH TODAY:",
            len(fresh_today),
            "| FINAL:",
            len(role_candidates[role]),
        )

    if not role_candidates:
        print(
            "NO ROLE CANDIDATES:",
            meal_type,
            roles,
        )
        return []

    # ------------------------------------------------------------
    # Remove roles that have no candidates
    # ------------------------------------------------------------

    usable_roles = [
        role
        for role in roles
        if role in role_candidates
        and role_candidates[role]
    ]

    if not usable_roles:
        return []

    # ------------------------------------------------------------
    # Search combinations
    # ------------------------------------------------------------

    best = None
    best_score = float("inf")

    # ------------------------------------------------------------
    # ONE ROLE
    # ------------------------------------------------------------

    if len(usable_roles) == 1:

        role = usable_roles[0]

        for food in role_candidates[role]:

            if food.id in daily_used_ids:
                continue

            for grams in get_portion_options(food):

                combination = [
                    (food, grams)
                ]

                score = combination_score(
                    combination,
                    target_calories,
                    target_protein,
                    profile,
                    usage_counts,
                    recent_ids,
                    meal_type,
                    meal_usage_counts,
                )

                if score < best_score:
                    best_score = score
                    best = combination

    # ------------------------------------------------------------
    # TWO ROLES
    # ------------------------------------------------------------

    elif len(usable_roles) == 2:

        role_a = usable_roles[0]
        role_b = usable_roles[1]

        for food_a in role_candidates[role_a]:

            if food_a.id in daily_used_ids:
                continue

            for food_b in role_candidates[role_b]:

                if food_b.id in daily_used_ids:
                    continue

                if food_a.id == food_b.id:
                    continue

                for grams_a in get_portion_options(food_a)[:3]:

                    for grams_b in get_portion_options(food_b)[:3]:

                        combination = [
                            (food_a, grams_a),
                            (food_b, grams_b),
                        ]

                        score = combination_score(
                            combination,
                            target_calories,
                            target_protein,
                            profile,
                            usage_counts,
                            recent_ids,
                            meal_type,
                            meal_usage_counts,
                        )

                        if score < best_score:
                            best_score = score
                            best = combination

    # ------------------------------------------------------------
    # THREE OR MORE ROLES
    # ------------------------------------------------------------

    else:

        # Use the first three usable roles.
        selected_roles = usable_roles[:3]

        role_a = selected_roles[0]
        role_b = selected_roles[1]
        role_c = selected_roles[2]

        for food_a in role_candidates[role_a]:

            if food_a.id in daily_used_ids:
                continue

            for food_b in role_candidates[role_b]:

                if food_b.id in daily_used_ids:
                    continue

                if food_a.id == food_b.id:
                    continue

                for food_c in role_candidates[role_c]:

                    if food_c.id in daily_used_ids:
                        continue

                    if (
                        food_c.id == food_a.id
                        or food_c.id == food_b.id
                    ):
                        continue

                    for grams_a in get_portion_options(food_a)[:3]:

                        for grams_b in get_portion_options(food_b)[:3]:

                            for grams_c in get_portion_options(food_c)[:3]:

                                combination = [
                                    (food_a, grams_a),
                                    (food_b, grams_b),
                                    (food_c, grams_c),
                                ]

                                score = combination_score(
                                    combination,
                                    target_calories,
                                    target_protein,
                                    profile,
                                    usage_counts,
                                    recent_ids,
                                    meal_type,
                                    meal_usage_counts,
                                )

                                if score < best_score:
                                    best_score = score
                                    best = combination

    # ------------------------------------------------------------
    # If no combination was found, try a single food fallback
    # ------------------------------------------------------------

    if not best:

        fallback_foods = []

        for role in usable_roles:

            fallback_foods.extend(
                role_candidates.get(
                    role,
                    [],
                )
            )

        # Remove duplicates while preserving order
        unique_foods = []
        seen_ids = set()

        for food in fallback_foods:

            if food.id in seen_ids:
                continue

            if food.id in daily_used_ids:
                continue

            seen_ids.add(food.id)
            unique_foods.append(food)

        for food in unique_foods[:50]:

            for grams in get_portion_options(food):

                combination = [
                    (food, grams)
                ]

                score = combination_score(
                    combination,
                    target_calories,
                    target_protein,
                    profile,
                    usage_counts,
                    recent_ids,
                    meal_type,
                    meal_usage_counts,
                )

                if score < best_score:
                    best_score = score
                    best = combination

    # ------------------------------------------------------------
    # Final validation
    # ------------------------------------------------------------

    if not best:
        print(
            "NO VALID COMBINATION:",
            meal_type,
            roles,
        )
        return []

    selected_ids = [
        food.id
        for food, _ in best
    ]

    # Never allow a food already used earlier today.
    if any(
        food_id in daily_used_ids
        for food_id in selected_ids
    ):
        print(
            "DUPLICATE BLOCKED:",
            selected_ids,
        )
        return []

    # Never allow the same food twice in one meal.
    if len(selected_ids) != len(set(selected_ids)):
        print(
            "INTERNAL DUPLICATE BLOCKED:",
            selected_ids,
        )
        return []

    print(
        "SELECTED:",
        [
            (
                food.id,
                food.name,
            )
            for food, _ in best
        ],
    )

    return best

# ============================================================
# FOOD → RESPONSE
# ============================================================

def food_to_dict(
    food: Food,
    grams: float
) -> Dict[str, Any]:

    nutrition = scaled_nutrition(
        food,
        grams
    )

    return {
        "id": food.id,

        "name": food.name,

        "category": food.category,

        "food_role": get_food_role(
            food
        ),

        "meal_types": (
            getattr(
                food,
                "meal_types",
                ""
            )
        ),

        "serving": {
            "amount_g": round(
                grams,
                1
            ),

            "unit": "g",

            "base_serving_size_g": (
                food.serving_size_g
            ),

            "base_serving_unit": (
                getattr(
                    food,
                    "serving_unit",
                    "serving"
                )
            ),
        },

        "nutrition": {
            key: round(
                value,
                1
            )
            for key, value
            in nutrition.items()
        },
    }


# ============================================================
# MEAL TOTALS
# ============================================================

def calculate_meal_totals(
    components: List[Tuple[Food, float]]
) -> Dict[str, float]:

    totals = calculate_combination(
        components
    )

    return {
        key: round(
            value,
            1
        )
        for key, value
        in totals.items()
    }


# ============================================================
# CREATE MEAL
# ============================================================

def create_meal(
    name: str,
    components: List[Tuple[Food, float]]
) -> Dict[str, Any]:

    foods = [
        food_to_dict(
            food,
            grams
        )
        for food, grams in components
    ]

    nutrition = calculate_meal_totals(
        components
    )

    return {
        "meal": name,
        "foods": foods,
        "nutrition": nutrition,
    }


def choose_viable_template(
    templates: List[List[str]],
    foods: List[Food],
    meal_type: str,
    start_index: int = 0,
) -> List[str]:
    """
    Select a meal template that can actually be built from the
    currently safe food pool.

    The old planner could select a template containing a role such
    as "meal" even when the database had no usable foods for that
    role. That caused find_best_combination() to return [] and the
    API to produce meals with empty foods/nutrition.

    We cycle through all templates and choose the first viable one.
    """
    if not templates:
        return []

    total = len(templates)
    start_index = start_index % total

    for offset in range(total):
        index = (start_index + offset) % total
        template = templates[index]

        if all(
            get_role_foods(
                foods,
                role,
                meal_type
            )
            for role in template
        ):
            return template

    # No complete template is available.
    # Returning the first template keeps the caller behavior
    # predictable; find_best_combination() will still safely return [].
    return templates[start_index]


# ============================================================
# GENERATE ONE DAY
# ============================================================

def generate_day(
    day_name: str,
    safe_foods: List[Food],
    daily_target_calories: float,
    daily_target_protein: float,
    profile: HealthProfile,
    usage_counts: Dict[int, int],
    recent_ids: List[int],
    meal_usage_counts: Dict[str, Dict[int, int]],
) -> Dict[str, Any]:

    daily_used_ids = set()

    meals = []

    # --------------------------------------------------------
    # Calculate meal targets
    # --------------------------------------------------------

    meal_targets = {}

    for meal_name, percentage in (
        MEAL_CALORIE_PERCENTAGES.items()
    ):

        meal_targets[meal_name] = {
            "calories": (
                daily_target_calories
                * percentage
            ),

            "protein": (
                daily_target_protein
                * percentage
            ),
        }

    # ========================================================
    # BREAKFAST
    # ========================================================


    # Use different breakfast compositions naturally by
    # selecting from all available templates.

    breakfast_templates = (
        MEAL_ROLES["breakfast"]
    )

    breakfast_template_index = (
        len(recent_ids)
        % len(breakfast_templates)
    )

    breakfast_roles = choose_viable_template(
        templates=breakfast_templates,
        foods=safe_foods,
        meal_type="breakfast",
        start_index=breakfast_template_index,
    )

    breakfast_components = find_best_combination(
        foods=safe_foods,
        roles=breakfast_roles,
        meal_type="breakfast",
        target_calories=(
            meal_targets["breakfast"]["calories"]
        ),
        target_protein=(
            meal_targets["breakfast"]["protein"]
        ),
        profile=profile,
        usage_counts=usage_counts,
        recent_ids=recent_ids,
        meal_usage_counts=meal_usage_counts,
        daily_used_ids=daily_used_ids,
    )

    for food, _ in breakfast_components:

        daily_used_ids.add(
            food.id
        )

    meals.append(
        create_meal(
            "Breakfast",
            breakfast_components
        )
    )

    # ========================================================
    # MORNING SNACK
    # ========================================================

    snack_templates = (
        MEAL_ROLES["morning_snack"]
    )

    snack_template_index = (
        len(recent_ids)
        % len(snack_templates)
    )

    morning_roles = choose_viable_template(
        templates=snack_templates,
        foods=safe_foods,
        meal_type="morning_snack",
        start_index=snack_template_index,
    )

    morning_components = find_best_combination(
        foods=safe_foods,
        roles=morning_roles,
        meal_type="morning_snack",
        target_calories=(
            meal_targets["morning_snack"]["calories"]
        ),
        target_protein=(
            meal_targets["morning_snack"]["protein"]
        ),
        profile=profile,
        usage_counts=usage_counts,
        recent_ids=recent_ids,
        meal_usage_counts=meal_usage_counts,
        daily_used_ids=daily_used_ids,
    )

    for food, _ in morning_components:

        daily_used_ids.add(
            food.id
        )

    meals.append(
        create_meal(
            "Morning Snack",
            morning_components
        )
    )

    # ========================================================
    # LUNCH
    # ========================================================

    lunch_templates = (
        MEAL_ROLES["lunch"]
    )

    lunch_template_index = (
        len(recent_ids)
        % len(lunch_templates)
    )

    lunch_roles = choose_viable_template(
        templates=lunch_templates,
        foods=safe_foods,
        meal_type="lunch",
        start_index=lunch_template_index,
    )

    lunch_components = find_best_combination(
        foods=safe_foods,
        roles=lunch_roles,
        meal_type="lunch",
        target_calories=(
            meal_targets["lunch"]["calories"]
        ),
        target_protein=(
            meal_targets["lunch"]["protein"]
        ),
        profile=profile,
        usage_counts=usage_counts,
        recent_ids=recent_ids,
        meal_usage_counts=meal_usage_counts,
        daily_used_ids=daily_used_ids,
    )

    for food, _ in lunch_components:

        daily_used_ids.add(
            food.id
        )

    meals.append(
        create_meal(
            "Lunch",
            lunch_components
        )
    )

    # ========================================================
    # EVENING SNACK
    # ========================================================

    evening_templates = (
        MEAL_ROLES["evening_snack"]
    )

    evening_template_index = (
        (
            len(recent_ids)
            + 1
        )
        % len(evening_templates)
    )

    evening_roles = choose_viable_template(
        templates=evening_templates,
        foods=safe_foods,
        meal_type="evening_snack",
        start_index=evening_template_index,
    )

    evening_components = find_best_combination(
        foods=safe_foods,
        roles=evening_roles,
        meal_type="evening_snack",
        target_calories=(
            meal_targets["evening_snack"]["calories"]
        ),
        target_protein=(
            meal_targets["evening_snack"]["protein"]
        ),
        profile=profile,
        usage_counts=usage_counts,
        recent_ids=recent_ids,
        meal_usage_counts=meal_usage_counts,
        daily_used_ids=daily_used_ids,
    )

    for food, _ in evening_components:

        daily_used_ids.add(
            food.id
        )

    meals.append(
        create_meal(
            "Evening Snack",
            evening_components
        )
    )

    # ========================================================
    # DINNER
    # ========================================================

    dinner_templates = (
        MEAL_ROLES["dinner"]
    )

    dinner_template_index = (
        (
            len(recent_ids)
            + 2
        )
        % len(dinner_templates)
    )

    dinner_roles = choose_viable_template(
        templates=dinner_templates,
        foods=safe_foods,
        meal_type="dinner",
        start_index=dinner_template_index,
    )

    dinner_components = find_best_combination(
        foods=safe_foods,
        roles=dinner_roles,
        meal_type="dinner",
        target_calories=(
            meal_targets["dinner"]["calories"]
        ),
        target_protein=(
            meal_targets["dinner"]["protein"]
        ),
        profile=profile,
        usage_counts=usage_counts,
        recent_ids=recent_ids,
        meal_usage_counts=meal_usage_counts,
        daily_used_ids=daily_used_ids,
    )

    for food, _ in dinner_components:

        daily_used_ids.add(
            food.id
        )

    meals.append(
        create_meal(
            "Dinner",
            dinner_components
        )
    )

    # ========================================================
    # UPDATE USAGE TRACKING
    # ========================================================

    today_food_ids = []

    for meal in meals:

        meal_name = (
            meal["meal"]
            .lower()
            .replace(" ", "_")
        )

        for food_data in meal["foods"]:

            food_id = food_data["id"]

            today_food_ids.append(
                food_id
            )

            usage_counts[food_id] = (
                usage_counts.get(
                    food_id,
                    0
                )
                + 1
            )

            if meal_name in meal_usage_counts:

                meal_usage_counts[
                    meal_name
                ][food_id] = (
                    meal_usage_counts[
                        meal_name
                    ].get(
                        food_id,
                        0
                    )
                    + 1
                )

    # ========================================================
    # DAILY TOTALS
    # ========================================================

    daily_calories = sum(
        meal["nutrition"]["calories"]
        for meal in meals
    )

    daily_protein = sum(
        meal["nutrition"]["protein_g"]
        for meal in meals
    )

    daily_carbs = sum(
        meal["nutrition"]["carbohydrates_g"]
        for meal in meals
    )

    daily_fat = sum(
        meal["nutrition"]["fat_g"]
        for meal in meals
    )

    daily_fiber = sum(
        meal["nutrition"]["fiber_g"]
        for meal in meals
    )

    daily_added_sugar = sum(
        meal["nutrition"]["added_sugar_g"]
        for meal in meals
    )

    daily_sodium = sum(
        meal["nutrition"]["sodium_mg"]
        for meal in meals
    )

    return {
        "day": day_name,

        "meals": meals,

        "daily_totals": {
            "calories": round(
                daily_calories
            ),

            "protein_g": round(
                daily_protein,
                1
            ),

            "carbohydrates_g": round(
                daily_carbs,
                1
            ),

            "fat_g": round(
                daily_fat,
                1
            ),

            "fiber_g": round(
                daily_fiber,
                1
            ),

            "added_sugar_g": round(
                daily_added_sugar,
                1
            ),

            "sodium_mg": round(
                daily_sodium
            ),
        }
    }


# ============================================================
# GENERATE 7-DAY PLAN
# ============================================================

def generate_7_day_plan(
    db: Session,
    profile: HealthProfile,
) -> Dict[str, Any]:

    # --------------------------------------------------------
    # Nutrition calculation
    # --------------------------------------------------------

    nutrition = (
        calculate_nutrition_profile(
            profile
        )
    )

    calorie_target = (
        nutrition["calorie_target"]
    )

    protein_target = (
        nutrition["macros"]["protein_g"]
    )

    # --------------------------------------------------------
    # Safe food pool
    # --------------------------------------------------------

    safe_foods = get_safe_foods(
        db,
        profile
    )

    if not safe_foods:

        raise ValueError(
            "No safe foods are available for this profile. "
            "Please review your diet type, allergies and safety settings."
        )

    # --------------------------------------------------------
    # Tracking
    # --------------------------------------------------------

    usage_counts: Dict[
        int,
        int
    ] = {}

    recent_ids: List[int] = []

    meal_usage_counts = {
        "breakfast": {},
        "morning_snack": {},
        "lunch": {},
        "evening_snack": {},
        "dinner": {},
    }

    days = []

    # --------------------------------------------------------
    # Generate seven days
    # --------------------------------------------------------

    for day_index, day_name in enumerate(
        DAY_NAMES
    ):

        day = generate_day(
            day_name=day_name,
            safe_foods=safe_foods,
            daily_target_calories=(
                calorie_target
            ),
            daily_target_protein=(
                protein_target
            ),
            profile=profile,
            usage_counts=usage_counts,
            recent_ids=recent_ids,
            meal_usage_counts=(
                meal_usage_counts
            ),
        )

        days.append(
            day
        )

        # ----------------------------------------------------
        # Recent food tracking
        # ----------------------------------------------------

        today_ids = []

        for meal in day["meals"]:

            for food in meal["foods"]:

                today_ids.append(
                    food["id"]
                )

        recent_ids.extend(
            today_ids
        )

        # Keep a larger recent history so the next day
        # strongly prefers different foods.
        recent_ids = (
            recent_ids[-70:]
        )

    # ========================================================
    # SAFETY FLAGS
    # ========================================================

    safety_flags = list(
        nutrition["safety_flags"]
    )

    if profile.recent_surgery:

        safety_flags.append(
            "Recent surgery detected. "
            "This generated plan requires review "
            "by the treating healthcare professional."
        )

    if profile.medical_conditions:

        if (
            profile.medical_conditions.lower()
            != "none"
        ):

            safety_flags.append(
                "Medical condition reported. "
                "The generated plan should be reviewed "
                "by a qualified professional."
            )

    # --------------------------------------------------------
    # Remove duplicates
    # --------------------------------------------------------

    unique_flags = []

    for flag in safety_flags:

        if flag not in unique_flags:

            unique_flags.append(
                flag
            )

    # ========================================================
    # FINAL RESULT
    # ========================================================

    return {
        "plan_type": (
            "7_day_personalized_plan"
        ),

        "targets": {
            "calories_per_day": (
                calorie_target
            ),

            "protein_g_per_day": (
                nutrition["macros"]["protein_g"]
            ),

            "carbohydrates_g_per_day": (
                nutrition["macros"]["carbohydrates_g"]
            ),

            "fat_g_per_day": (
                nutrition["macros"]["fat_g"]
            ),

            "fiber_g_per_day": (
                nutrition["macros"]["fiber_g"]
            ),
        },

        "nutrition_summary": {
            "bmi": nutrition["bmi"],

            "bmi_category": (
                nutrition["bmi_category"]
            ),

            "bmr": nutrition["bmr"],

            "tdee": nutrition["tdee"],

            "goal": nutrition["goal"],
        },

        "safety": {
            "requires_professional_review": bool(
                unique_flags
            ),

            "flags": unique_flags,
        },

        "days": days,

        "disclaimer": (
            "This is an automated nutrition-planning "
            "tool and not a medical prescription. "
            "Medical conditions, allergies, recent surgery "
            "and other health concerns should be reviewed "
            "by an appropriate healthcare professional."
        ),
    }
