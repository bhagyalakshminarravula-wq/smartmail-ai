import re
from datetime import datetime, timedelta, timezone

import jwt
from bson import ObjectId
from flask import Blueprint, current_app, g, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from backend.common import api_error, require_auth, utc_now
from backend.database import get_database

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    location = str(data.get("location", "")).strip()[:100]
    if len(name) < 2 or len(name) > 80:
        return api_error("Name must be between 2 and 80 characters.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(email) > 254:
        return api_error("Enter a valid email address.")
    if len(password) < 8 or len(password) > 128:
        return api_error("Password must be between 8 and 128 characters.")
    db = get_database()
    if db.users.find_one({"email": email}):
        return api_error("An account with this email already exists.", 409)
    user_id = str(ObjectId())
    now = utc_now()
    db.users.insert_one({
        "_id": ObjectId(user_id),
        "name": name,
        "email": email,
        "password_hash": generate_password_hash(password),
        "created_at": now,
    })
    db.farmer_profiles.insert_one({
        "user_id": user_id,
        "location": location,
        "language": "en",
        "created_at": now,
        "updated_at": now,
    })
    return jsonify({"token": _token(user_id), "user": {"id": user_id, "name": name, "email": email}}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    db = get_database()
    user = db.users.find_one({"email": email})
    if not user or not check_password_hash(user["password_hash"], password):
        return api_error("Email or password is incorrect.", 401)
    return jsonify({
        "token": _token(str(user["_id"])),
        "user": {"id": str(user["_id"]), "name": user["name"], "email": user["email"]},
    })


@auth_bp.get("/me")
@require_auth
def me():
    user = g.db.users.find_one({"_id": ObjectId(g.user_id)}, {"password_hash": 0})
    profile = g.db.farmer_profiles.find_one(
        {"user_id": g.user_id},
        {"_id": 0, "location": 1, "language": 1},
    )
    if not user:
        return api_error("Account was not found.", 404)
    return jsonify({
        "user": {"id": str(user["_id"]), "name": user["name"], "email": user["email"]},
        "profile": profile or {},
    })


@auth_bp.put("/profile")
@require_auth
def update_profile():
    data = request.get_json(silent=True) or {}
    location = str(data.get("location", "")).strip()
    language = data.get("language", "en")
    if len(location) > 100 or language not in {"en", "te"}:
        return api_error("Enter a valid location and language.")
    g.db.farmer_profiles.update_one(
        {"user_id": g.user_id},
        {"$set": {"location": location, "language": language, "updated_at": utc_now()}},
        upsert=True,
    )
    return jsonify({"message": "Profile updated."})


def _token(user_id):
    now = datetime.now(timezone.utc)
    return jwt.encode({
        "sub": user_id,
        "iat": now,
        "exp": now + timedelta(hours=current_app.config["JWT_EXPIRY_HOURS"]),
    }, current_app.config["JWT_SECRET_KEY"], algorithm=current_app.config["JWT_ALGORITHM"])
