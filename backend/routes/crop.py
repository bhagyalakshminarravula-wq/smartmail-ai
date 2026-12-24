from flask import Blueprint, g, jsonify, request

from backend.agents.crop_agent import recommend_crops
from backend.agents.gemini import AgentUnavailable
from backend.agents.fertilizer_agent import recommend_fertilizer
from backend.common import api_error, require_auth, utc_now
from backend.routes.recommendations import save_recommendation

crop_bp = Blueprint("crop", __name__, url_prefix="/api")


def _number(data, name, minimum, maximum, optional=False):
    value = data.get(name)
    if optional and value in (None, ""):
        return None
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{name.replace('_', ' ').capitalize()} must be a number.")
    if not minimum <= value <= maximum:
        raise ValueError(f"{name.replace('_', ' ').capitalize()} must be between {minimum} and {maximum}.")
    return value


@crop_bp.post("/crop/recommend")
@require_auth
def crop_recommend():
    data = request.get_json(silent=True) or {}
    soil_type = str(data.get("soil_type", "")).strip()[:80]
    location = str(data.get("location", "")).strip()[:100]
    season = str(data.get("season", "")).strip()[:40]
    if not soil_type or not location:
        return api_error("Soil type and location are required.")
    try:
        field_data = {
            "soil_type": soil_type,
            "soil_ph": _number(data, "soil_ph", 0, 14),
            "temperature_c": _number(data, "temperature_c", -20, 60),
            "humidity_percent": _number(data, "humidity_percent", 0, 100),
            "rainfall_mm": _number(data, "rainfall_mm", 0, 10000),
            "location": location,
            "season": season,
        }
    except ValueError as exc:
        return api_error(str(exc))
    try:
        result = recommend_crops(field_data)
    except (AgentUnavailable, ValueError) as exc:
        return api_error(str(exc), 503)
    record = {**field_data, "user_id": g.user_id, "result": result, "created_at": utc_now()}
    g.db.crop_records.insert_one(record)
    save_recommendation(g.db, g.user_id, "crop", result)
    return jsonify(result)


@crop_bp.post("/fertilizer/recommend")
@require_auth
def fertilizer_recommend():
    data = request.get_json(silent=True) or {}
    crop = str(data.get("crop", "")).strip()[:80]
    soil_type = str(data.get("soil_type", "")).strip()[:80]
    if not crop or not soil_type:
        return api_error("Crop and soil type are required.")
    try:
        field_data = {
            "crop": crop,
            "soil_type": soil_type,
            "soil_ph": _number(data, "soil_ph", 0, 14, optional=True),
            "field_stage": str(data.get("field_stage", "")).strip()[:80],
            "soil_test_notes": str(data.get("soil_test_notes", "")).strip()[:500],
        }
    except ValueError as exc:
        return api_error(str(exc))
    try:
        result = recommend_fertilizer(field_data)
    except (AgentUnavailable, ValueError) as exc:
        return api_error(str(exc), 503)
    save_recommendation(g.db, g.user_id, "fertilizer", result)
    return jsonify(result)
