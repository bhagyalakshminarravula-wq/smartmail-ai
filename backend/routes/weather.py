from flask import Blueprint, jsonify, request

from backend.agents.weather_agent import get_weather
from backend.common import api_error, g, require_auth, utc_now

weather_bp = Blueprint("weather", __name__, url_prefix="/api/weather")


@weather_bp.get("")
@require_auth
def weather():
    location = str(request.args.get("location", "")).strip()[:100]
    if len(location) < 2:
        return api_error("Enter a town, district, or city for weather.")
    try:
        result = get_weather(location)
        g.db.weather_history.insert_one({
            "user_id": g.user_id,
            "location": location,
            "result": result,
            "created_at": utc_now(),
        })
        return jsonify(result)
    except ValueError as exc:
        return api_error(str(exc), 404)
    except RuntimeError as exc:
        return api_error(str(exc), 503)
