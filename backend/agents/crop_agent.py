from pathlib import Path

import joblib
from flask import current_app

from backend.agents.gemini import AgentUnavailable, generate_json


def _recommend_with_model(data, model_path):
    try:
        model = joblib.load(model_path)
        probabilities = model.predict_proba([data])[0]
        classifier = model.named_steps["classifier"]
        ranked = sorted(
            zip(classifier.classes_, probabilities),
            key=lambda item: item[1],
            reverse=True,
        )[:3]
    except (OSError, ValueError, KeyError, AttributeError, TypeError) as exc:
        raise AgentUnavailable("The configured crop model could not produce a result.") from exc
    return {
        "recommendations": [
            {
                "crop": str(crop),
                "suitability": "Model-ranked candidate",
                "reasons": [
                    "Ranked by the configured model using the supplied soil and climate fields."
                ],
                "cautions": [
                    "The model score is not a calibrated probability or a guarantee of field suitability."
                ],
            }
            for crop, _score in ranked
        ],
        "note": (
            "This ranking reflects the configured model's training data. "
            "Validate the model and local crop suitability with an agricultural expert."
        ),
        "source": "local_ml_model",
    }


def recommend_crops(data):
    configured_model = current_app.config.get("CROP_MODEL_PATH")
    if configured_model:
        model_path = Path(configured_model)
        if not model_path.is_absolute():
            from backend.config import ROOT_DIR

            model_path = ROOT_DIR / model_path
        if not model_path.is_file():
            raise AgentUnavailable(
                f"The configured crop model was not found at {model_path}. Check CROP_MODEL_PATH."
            )
        return _recommend_with_model(data, model_path)

    prompt = (
        "Act as a cautious agricultural advisory assistant. Use only the farmer's supplied "
        "measurements; do not claim certainty or invent local facts. Return JSON with keys "
        '"recommendations" (array of up to 3 objects, each having "crop", "suitability", '
        '"reasons" (array), and "cautions" (array)), and "note" (string). State that field '
        "soil testing/local extension advice may be needed. Farmer data: "
        f"{data}"
    )
    result = generate_json(prompt)
    if not isinstance(result, dict) or not isinstance(result.get("recommendations"), list):
        raise ValueError("AI response did not contain crop recommendations.")
    if len(result["recommendations"]) > 3 or any(
        not isinstance(item, dict)
        or not isinstance(item.get("crop"), str)
        or not isinstance(item.get("reasons", []), list)
        or not isinstance(item.get("cautions", []), list)
        for item in result["recommendations"]
    ):
        raise ValueError("AI response contained invalid crop recommendation details.")
    result["source"] = "gemini"
    return result
