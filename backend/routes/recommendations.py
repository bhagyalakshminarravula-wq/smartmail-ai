from bson import ObjectId
from flask import Blueprint, g, jsonify, request

from backend.agents.coordinator import route_request
from backend.agents.decision_agent import combine_recommendations
from backend.agents.gemini import AgentUnavailable
from backend.agents.irrigation_agent import recommend_irrigation
from backend.common import api_error, require_auth, utc_now

recommendations_bp = Blueprint("recommendations", __name__, url_prefix="/api")


@recommendations_bp.post("/agent/route")
@require_auth
def agent_route():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message or len(message) > 1500:
        return api_error("Enter a farming request up to 1500 characters.")
    return jsonify(route_request(message))


def save_recommendation(db, user_id, kind, result):
    db.recommendations.insert_one({
        "user_id": user_id,
        "type": kind,
        "result": result,
        "created_at": utc_now(),
    })


@recommendations_bp.post("/irrigation/recommend")
@require_auth
def irrigation_recommend():
    data = request.get_json(silent=True) or {}
    try:
        moisture = float(data.get("soil_moisture_percent"))
    except (TypeError, ValueError):
        return api_error("Soil moisture must be a number.")
    if not 0 <= moisture <= 100:
        return api_error("Soil moisture must be between 0 and 100.")
    rain = data.get("forecast_rainfall_mm")
    if rain not in (None, ""):
        try:
            rain = float(rain)
        except (TypeError, ValueError):
            return api_error("Forecast rainfall must be a number.")
        if not 0 <= rain <= 10000:
            return api_error("Forecast rainfall must be between 0 and 10000 mm.")
    result = recommend_irrigation({
        "soil_moisture_percent": moisture,
        "forecast_rainfall_mm": rain,
    })
    save_recommendation(g.db, g.user_id, "irrigation", result)
    return jsonify(result)


@recommendations_bp.post("/decision")
@require_auth
def decision():
    data = request.get_json(silent=True) or {}
    crop_result = data.get("crop_result")
    weather_result = data.get("weather_result")
    irrigation_result = data.get("irrigation_result")
    if not any([crop_result, weather_result, irrigation_result]):
        return api_error("Run at least one farming analysis before combining results.")
    context = {
        "crop": crop_result,
        "weather": weather_result,
        "irrigation": irrigation_result,
        "farmer_notes": str(data.get("farmer_notes", "")).strip()[:500],
    }
    try:
        result = combine_recommendations(context)
    except (AgentUnavailable, ValueError) as exc:
        return api_error(str(exc), 503)
    save_recommendation(g.db, g.user_id, "decision", result)
    return jsonify(result)


@recommendations_bp.get("/history")
@require_auth
def history():
    kind = str(request.args.get("type", "")).strip()
    query = {"user_id": g.user_id}
    if kind in {"crop", "disease", "fertilizer", "irrigation", "decision"}:
        query["type"] = kind
    text = str(request.args.get("q", "")).strip().lower()[:80]
    entries = []
    for collection_name, entry_type in [
        ("crop_records", "crop"),
        ("disease_reports", "disease"),
        ("weather_history", "weather"),
        ("recommendations", None),
    ]:
        collection_query = {"user_id": g.user_id}
        if entry_type and kind and kind != entry_type:
            continue
        if collection_name == "recommendations" and kind in {"crop", "disease", "weather"}:
            continue
        if collection_name == "recommendations" and kind in {"fertilizer", "irrigation", "decision"}:
            collection_query["type"] = kind
        cursor = g.db[collection_name].find(collection_query).sort("created_at", -1).limit(100)
        for document in cursor:
            item_kind = entry_type or document.get("type", "recommendation")
            item = {
                "id": str(document["_id"]),
                "type": item_kind,
                "created_at": document.get("created_at").isoformat() if document.get("created_at") else None,
                "result": document.get("result", {}),
                "label": document.get("crop") or (
                    (document.get("result", {}).get("recommendations") or [{}])[0].get("crop")
                    if item_kind == "crop" else item_kind.title()
                ),
            }
            if text and text not in str(item).lower():
                continue
            entries.append(item)
    entries.sort(key=lambda item: item["created_at"] or "", reverse=True)
    return jsonify({"items": entries[:100]})


@recommendations_bp.post("/feedback")
@require_auth
def feedback():
    data = request.get_json(silent=True) or {}
    rating = data.get("rating")
    message = str(data.get("message", "")).strip()
    if rating not in {1, 2, 3, 4, 5} or len(message) > 1000:
        return api_error("Choose a 1–5 rating and keep feedback under 1000 characters.")
    g.db.feedback.insert_one({
        "user_id": g.user_id,
        "rating": rating,
        "message": message,
        "created_at": utc_now(),
    })
    return jsonify({"message": "Thank you for your feedback."}), 201


@recommendations_bp.post("/chat")
@require_auth
def chat():
    from backend.agents.gemini import ask

    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message or len(message) > 1500:
        return api_error("Enter a question up to 1500 characters.")
    language = data.get("language")
    if language not in {"en", "te"}:
        profile = g.db.farmer_profiles.find_one({"user_id": g.user_id}, {"language": 1})
        language = profile.get("language", "en") if profile else "en"
    language_instruction = (
        "Respond in Telugu." if language == "te" else "Respond in English."
    )
    prompt = (
        "You are AgroSmart AI, an agricultural information assistant. Give concise, cautious "
        "educational guidance. Do not claim to diagnose diseases or prescribe pesticide or "
        "fertilizer doses. Encourage local expert advice for consequential decisions. "
        f"{language_instruction} "
        f"Farmer question: {message}"
    )
    try:
        answer = ask(prompt)
    except AgentUnavailable as exc:
        return api_error(str(exc), 503)
    g.db.chat_history.insert_one({
        "user_id": g.user_id,
        "question": message,
        "answer": answer,
        "language": language,
        "created_at": utc_now(),
    })
    return jsonify({"answer": answer})


@recommendations_bp.get("/chat/history")
@require_auth
def chat_history():
    try:
        limit = min(max(int(request.args.get("limit", 50)), 1), 100)
    except ValueError:
        return api_error("History limit must be a whole number.")
    messages = g.db.chat_history.find(
        {"user_id": g.user_id},
        {"question": 1, "answer": 1, "language": 1, "created_at": 1},
    ).sort("created_at", -1).limit(limit)
    items = [{
        "question": item.get("question", ""),
        "answer": item.get("answer", ""),
        "language": item.get("language", "en"),
        "created_at": item["created_at"].isoformat() if item.get("created_at") else None,
    } for item in reversed(list(messages))]
    return jsonify({"items": items})


@recommendations_bp.post("/contact")
@require_auth
def contact():
    data = request.get_json(silent=True) or {}
    subject = str(data.get("subject", "")).strip()
    message = str(data.get("message", "")).strip()
    if not subject or len(subject) > 120 or len(message) < 5 or len(message) > 2000:
        return api_error("Enter a subject and a message between 5 and 2000 characters.")
    g.db.feedback.insert_one({
        "user_id": g.user_id,
        "type": "contact",
        "subject": subject,
        "message": message,
        "created_at": utc_now(),
    })
    return jsonify({"message": "Your message has been received."}), 201


@recommendations_bp.get("/dashboard")
@require_auth
def dashboard():
    db = g.db
    farmer_count = db.users.count_documents({})
    crop_count = db.crop_records.count_documents({"user_id": g.user_id})
    disease_count = db.disease_reports.count_documents({"user_id": g.user_id})
    recent = list(db.recommendations.find({"user_id": g.user_id}).sort("created_at", -1).limit(4))
    recent_items = [{
        "id": str(item["_id"]),
        "type": item.get("type"),
        "result": item.get("result"),
        "created_at": item.get("created_at").isoformat() if item.get("created_at") else None,
    } for item in recent]
    user = db.users.find_one({"_id": ObjectId(g.user_id)}, {"name": 1})
    profile = db.farmer_profiles.find_one(
        {"user_id": g.user_id},
        {"location": 1, "language": 1},
    )
    return jsonify({
        "registered_farmers": farmer_count,
        "crop_analyses": crop_count,
        "disease_reports": disease_count,
        "recent_recommendations": recent_items,
        "name": user.get("name", "") if user else "",
        "location": profile.get("location", "") if profile else "",
    })
