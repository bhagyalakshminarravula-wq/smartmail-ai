from backend.agents.gemini import generate_json


def recommend_fertilizer(data):
    prompt = (
        "Give cautious, educational fertilizer guidance using only supplied crop/soil data. "
        "Never prescribe exact dosage without soil test results and local label guidance. "
        "Return JSON keys: " '"suggestions" (array of objects with "nutrient_or_product", '
        '"purpose", "safe_use"), "missing_information" (array), and "disclaimer" (string). '
        f"Farmer data: {data}"
    )
    result = generate_json(prompt)
    if not isinstance(result, dict) or not isinstance(result.get("suggestions"), list):
        raise ValueError("AI response did not contain fertilizer suggestions.")
    if any(
        not isinstance(item, dict)
        or not isinstance(item.get("nutrient_or_product"), str)
        or not isinstance(item.get("purpose"), str)
        or not isinstance(item.get("safe_use"), str)
        for item in result["suggestions"]
    ):
        raise ValueError("AI response contained invalid fertilizer guidance.")
    return result
