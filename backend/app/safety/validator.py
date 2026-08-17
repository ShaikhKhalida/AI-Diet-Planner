from app.safety.rules import MEDICAL_RULES


def validate_food(food_name: str, profile):
    food = food_name.lower()

    problems = []

    if profile.has_diabetes:
        for item in MEDICAL_RULES["diabetes"]["avoid"]:
            if item in food:
                problems.append(
                    f"Potential diabetes-related conflict: {item}"
                )

    if profile.allergies:
        allergies = profile.allergies.lower()

        if "peanut" in allergies or "groundnut" in allergies:
            for item in MEDICAL_RULES["peanut_allergy"]["avoid"]:
                if item in food:
                    problems.append(
                        f"Allergy conflict: {item}"
                    )

    return {
        "food": food_name,
        "safe": len(problems) == 0,
        "problems": problems
    }