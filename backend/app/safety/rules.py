MEDICAL_RULES = {
    "diabetes": {
    "avoid": [
        "soft drink",
        "soft drinks",
        "soda",
        "sugary drink",
        "sugary drinks",
        "added sugar",
        "syrup",
        "candy",
        "sweetened beverage",
        "sweetened beverages"
    ],
    "flag": "Monitor carbohydrate and added-sugar intake."
},

    "peanut_allergy": {
        "avoid": [
            "peanut",
            "peanut butter",
            "groundnut"
        ],
        "flag": "Avoid peanut-containing foods."
    },

    "hypertension": {
        "avoid": [
            "very salty foods",
            "high sodium processed foods"
        ],
        "flag": "Pay attention to sodium intake."
    }
}


def get_safety_flags(profile):
    flags = []

    if profile.has_diabetes:
        flags.append({
            "condition": "diabetes",
            "message": MEDICAL_RULES["diabetes"]["flag"]
        })

    if profile.has_hypertension:
        flags.append({
            "condition": "hypertension",
            "message": MEDICAL_RULES["hypertension"]["flag"]
        })

    if profile.allergies:
        allergies = profile.allergies.lower()

        if "peanut" in allergies or "groundnut" in allergies:
            flags.append({
                "condition": "peanut_allergy",
                "message": MEDICAL_RULES["peanut_allergy"]["flag"]
            })

    if profile.recent_surgery:
        flags.append({
            "condition": "recent_surgery",
            "message": (
                "Recent surgery detected. "
                "Dietary recommendations should be "
                "reviewed with the treating healthcare professional."
            )
        })

    if profile.medical_conditions:
        if profile.medical_conditions.lower() != "none":
            flags.append({
                "condition": "medical_condition",
                "message": (
                    "A medical condition was reported. "
                    "Personalized medical nutrition advice "
                    "should be reviewed by a qualified professional."
                )
            })

    return flags