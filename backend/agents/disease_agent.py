import base64

from backend.agents.gemini import generate_json


def analyze_leaf(image_bytes, mime_type, crop=None):
    prompt = (
        "Inspect this crop leaf photo for visible disease signs. Do not infer a disease if "
        "the image is unclear or the evidence is insufficient. Return JSON with keys: "
        '"status" ("possible_match", "uncertain", or "unavailable"), "possible_disease" '
        '(string or null), "confidence" (number from 0 to 1 or null), '
        '"visible_symptoms" (array), "preventive_measures" (array), "image_quality" '
        '(short string), and "expert_verification_required" (boolean). This is preliminary '
        "guidance, not a diagnosis. If uncertain, status must be uncertain and disease null. "
        "Support common crops including tomato, potato, rice, and other crops when the "
        "photo provides enough evidence; if the photo is not a recognizable crop leaf, "
        "return uncertain and do not name a disease. "
        f"Farmer-reported crop (may be blank): {crop or 'not supplied'}."
    )
    result = generate_json(
        prompt,
        {"mimeType": mime_type, "data": base64.b64encode(image_bytes).decode("ascii")},
    )
    if not isinstance(result, dict):
        raise ValueError("AI response did not contain a disease review.")
    return result
