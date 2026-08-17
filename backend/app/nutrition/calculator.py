from typing import Dict, Any


ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.20,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.90,
}


GOAL_ADJUSTMENTS = {
    "weight_loss": -500,
    "weight_gain": 300,
    "muscle_gain": 200,
    "maintenance": 0,
}


def normalize_gender(gender: str) -> str:
    """
    Normalize gender values coming from the profile.
    """

    if not gender:
        return "other"

    value = gender.strip().lower()

    if value in ["male", "m", "man"]:
        return "male"

    if value in ["female", "f", "woman"]:
        return "female"

    return "other"


def normalize_activity_level(activity_level: str) -> str:
    """
    Convert common activity-level names into our internal values.
    """

    if not activity_level:
        return "sedentary"

    value = activity_level.strip().lower().replace("-", "_").replace(" ", "_")

    aliases = {
        "sedentary": "sedentary",
        "inactive": "sedentary",

        "light": "light",
        "lightly_active": "light",
        "light_activity": "light",

        "moderate": "moderate",
        "moderately_active": "moderate",
        "moderate_activity": "moderate",

        "active": "active",
        "very_active": "very_active",
        "highly_active": "very_active",
    }

    return aliases.get(value, "sedentary")


def normalize_goal(goal: str) -> str:
    """
    Normalize user goal.
    """

    if not goal:
        return "maintenance"

    value = goal.strip().lower().replace("-", "_").replace(" ", "_")

    aliases = {
        "weight_loss": "weight_loss",
        "lose_weight": "weight_loss",
        "loss": "weight_loss",

        "weight_gain": "weight_gain",
        "gain_weight": "weight_gain",
        "gain": "weight_gain",

        "muscle_gain": "muscle_gain",
        "build_muscle": "muscle_gain",
        "muscle": "muscle_gain",

        "maintenance": "maintenance",
        "maintain": "maintenance",
    }

    return aliases.get(value, "maintenance")


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    """
    BMI = weight(kg) / height(m)^2
    """

    if weight_kg <= 0:
        raise ValueError("Weight must be greater than zero.")

    if height_cm <= 0:
        raise ValueError("Height must be greater than zero.")

    height_m = height_cm / 100

    bmi = weight_kg / (height_m ** 2)

    return round(bmi, 2)


def get_bmi_category(bmi: float) -> str:
    """
    General adult BMI categories.
    """

    if bmi < 18.5:
        return "underweight"

    if bmi < 25:
        return "healthy_range"

    if bmi < 30:
        return "overweight"

    return "obesity_range"


def calculate_bmr(
    weight_kg: float,
    height_cm: float,
    age: int,
    gender: str,
) -> float:
    """
    Mifflin-St Jeor equation.

    Male:
    10W + 6.25H - 5A + 5

    Female:
    10W + 6.25H - 5A - 161

    For other/unspecified gender we use the midpoint between
    the male and female constants rather than pretending the
    equation provides a validated value for that category.
    """

    if weight_kg <= 0:
        raise ValueError("Weight must be greater than zero.")

    if height_cm <= 0:
        raise ValueError("Height must be greater than zero.")

    if age <= 0:
        raise ValueError("Age must be greater than zero.")

    normalized_gender = normalize_gender(gender)

    base = (
        10 * weight_kg
        + 6.25 * height_cm
        - 5 * age
    )

    if normalized_gender == "male":
        bmr = base + 5

    elif normalized_gender == "female":
        bmr = base - 161

    else:
        # Midpoint of +5 and -161.
        bmr = base - 78

    return round(bmr, 2)


def calculate_tdee(
    bmr: float,
    activity_level: str,
) -> float:
    """
    TDEE = BMR × activity multiplier
    """

    normalized_activity = normalize_activity_level(activity_level)

    multiplier = ACTIVITY_MULTIPLIERS[normalized_activity]

    tdee = bmr * multiplier

    return round(tdee, 2)


def calculate_calorie_target(
    tdee: float,
    goal: str,
) -> Dict[str, Any]:
    """
    Estimate daily calorie target based on TDEE and goal.

    This is an estimation for a software planner,
    not a medical prescription.
    """

    normalized_goal = normalize_goal(goal)

    adjustment = GOAL_ADJUSTMENTS[normalized_goal]

    target = tdee + adjustment

    safety_flags = []

    # Avoid presenting extremely low estimated targets
    # as ordinary recommendations.
    if target < 1200:
        safety_flags.append(
            "Estimated calorie target is very low and requires professional review."
        )

    if target > 4500:
        safety_flags.append(
            "Estimated calorie target is unusually high and requires professional review."
        )

    return {
        "goal": normalized_goal,
        "adjustment_kcal": adjustment,
        "target_calories": round(target),
        "safety_flags": safety_flags,
    }


def calculate_macros(
    calories: float,
    weight_kg: float,
    goal: str,
) -> Dict[str, Any]:
    """
    Estimate daily macronutrient targets.

    Protein is set first, then fat, and carbohydrate receives
    the remaining calories.

    These are planning estimates, not medical prescriptions.
    """

    normalized_goal = normalize_goal(goal)

    # Planning protein targets.
    protein_per_kg = {
        "weight_loss": 1.6,
        "weight_gain": 1.4,
        "muscle_gain": 1.8,
        "maintenance": 1.2,
    }

    protein_g = weight_kg * protein_per_kg[normalized_goal]

    # Keep protein within a broad calorie-based planning range.
    minimum_protein_g = (calories * 0.10) / 4
    maximum_protein_g = (calories * 0.35) / 4

    protein_g = max(
        minimum_protein_g,
        min(protein_g, maximum_protein_g)
    )

    # Fat approximately 30% of calories.
    fat_g = (calories * 0.30) / 9

    # Remaining calories go to carbohydrate.
    protein_calories = protein_g * 4
    fat_calories = fat_g * 9

    carbohydrate_calories = calories - protein_calories - fat_calories

    carbohydrate_g = max(
        0,
        carbohydrate_calories / 4
    )

    fiber_g = (calories / 1000) * 14

    return {
        "protein_g": round(protein_g, 1),
        "carbohydrates_g": round(carbohydrate_g, 1),
        "fat_g": round(fat_g, 1),
        "fiber_g": round(fiber_g, 1),
    }


def calculate_nutrition_profile(profile) -> Dict[str, Any]:
    """
    Calculate the complete nutrition profile from a HealthProfile object.
    """

    bmi = calculate_bmi(
        profile.weight_kg,
        profile.height_cm,
    )

    bmi_category = get_bmi_category(bmi)

    bmr = calculate_bmr(
        weight_kg=profile.weight_kg,
        height_cm=profile.height_cm,
        age=profile.age,
        gender=profile.gender,
    )

    tdee = calculate_tdee(
        bmr=bmr,
        activity_level=profile.activity_level,
    )

    calorie_result = calculate_calorie_target(
        tdee=tdee,
        goal=profile.goal,
    )

    macros = calculate_macros(
        calories=calorie_result["target_calories"],
        weight_kg=profile.weight_kg,
        goal=profile.goal,
    )

    safety_flags = list(calorie_result["safety_flags"])

    # Existing medical information should influence the
    # application's safety layer.
    if getattr(profile, "has_diabetes", False):
        safety_flags.append(
            "Diabetes profile detected. Meal plans require diabetes-aware food selection and professional review when appropriate."
        )

    if getattr(profile, "has_hypertension", False):
        safety_flags.append(
            "Hypertension profile detected. Sodium-conscious food selection is required."
        )

    if getattr(profile, "has_thyroid", False):
        safety_flags.append(
            "Thyroid condition detected. Personalized medical dietary advice should be reviewed by a qualified professional."
        )

    if getattr(profile, "recent_surgery", False):
        safety_flags.append(
            "Recent surgery detected. Diet recommendations should be reviewed by the treating healthcare professional."
        )

    return {
        "bmi": bmi,
        "bmi_category": bmi_category,
        "bmr": bmr,
        "tdee": tdee,
        "goal": normalize_goal(profile.goal),
        "calorie_target": calorie_result["target_calories"],
        "calorie_adjustment": calorie_result["adjustment_kcal"],
        "macros": macros,
        "safety_flags": safety_flags,
    }