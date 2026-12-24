import json
import re

import requests
from flask import current_app


class AgentUnavailable(Exception):
    pass


def _generate(parts, json_response=True):
    api_key = current_app.config["GEMINI_API_KEY"]
    if not api_key:
        raise AgentUnavailable(
            "AI recommendations are unavailable because GEMINI_API_KEY is not configured."
        )
    model = current_app.config["GEMINI_MODEL"]
    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    body = {"contents": [{"parts": parts}]}
    if json_response:
        body["generationConfig"] = {"responseMimeType": "application/json"}
    try:
        response = requests.post(url, json=body, timeout=35)
        response.raise_for_status()
        payload = response.json()
        text = payload["candidates"][0]["content"]["parts"][0]["text"]
    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError) as exc:
        raise AgentUnavailable("The AI service could not complete this request.") from exc
    if not json_response:
        return text.strip()
    try:
        return json.loads(text)
    except (TypeError, json.JSONDecodeError):
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if not match:
            raise AgentUnavailable("The AI service returned an unreadable response.")
        try:
            return json.loads(match.group(0))
        except (TypeError, json.JSONDecodeError) as exc:
            raise AgentUnavailable("The AI service returned an unreadable response.") from exc


def generate_json(prompt, image_part=None):
    parts = [{"text": prompt}]
    if image_part:
        parts.append({"inlineData": image_part})
    return _generate(parts)


def ask(prompt):
    return _generate([{"text": prompt}], json_response=False)
