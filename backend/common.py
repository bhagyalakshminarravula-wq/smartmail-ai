from datetime import datetime, timezone
from functools import wraps

import jwt
from flask import current_app, g, jsonify, request

from backend.database import get_database


def utc_now():
    return datetime.now(timezone.utc)


def api_error(message, status=400):
    return jsonify({"error": message}), status


def require_auth(fn):
    @wraps(fn)
    def decorated(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")
        token = authorization[7:] if authorization.startswith("Bearer ") else ""
        if not token:
            return api_error("Please sign in to continue.", 401)
        try:
            payload = jwt.decode(
                token,
                current_app.config["JWT_SECRET_KEY"],
                algorithms=[current_app.config["JWT_ALGORITHM"]],
            )
        except jwt.ExpiredSignatureError:
            return api_error("Your session expired. Please sign in again.", 401)
        except jwt.InvalidTokenError:
            return api_error("Invalid sign-in token.", 401)
        g.user_id = payload["sub"]
        g.db = get_database()
        return fn(*args, **kwargs)

    return decorated


def clean_document(document):
    if not document:
        return None
    result = dict(document)
    result["id"] = str(result.pop("_id"))
    for key, value in list(result.items()):
        if isinstance(value, datetime):
            result[key] = value.isoformat()
    return result
