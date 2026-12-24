from backend.agents.gemini import generate_json


def combine_recommendations(context):
    prompt = (
        "You are the decision agent coordinating crop, weather, fertilizer, and irrigation "
        "advice. Summarize only the attached agent outputs; do not add unsupported facts or "
        "override safety warnings. Return JSON with keys " '"summary" (string), "priorities" '
        "(array of up to 4 strings), and " '"safety_notes" (array of strings). '
        f"Agent outputs: {context}"
    )
    result = generate_json(prompt)
    if not isinstance(result, dict) or not isinstance(result.get("summary"), str):
        raise ValueError("AI response did not contain a combined summary.")
    for key in ("priorities", "safety_notes"):
        if not isinstance(result.get(key, []), list) or not all(
            isinstance(item, str) for item in result.get(key, [])
        ):
            raise ValueError("AI response contained invalid decision guidance.")
    return result
