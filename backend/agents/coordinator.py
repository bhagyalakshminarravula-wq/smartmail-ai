INTENT_WORDS = {
    "disease": (
        "disease", "leaf", "spot", "blight", "infection", "yellow leaf", "fungus",
        "వ్యాధి", "ఆకు", "మచ్చ", "పురుగు",
    ),
    "weather": (
        "weather", "rain", "temperature", "forecast", "humidity", "వాతావరణం",
        "వర్షం", "ఉష్ణోగ్రత",
    ),
    "crop": (
        "recommend crop", "which crop", "crop to grow", "crop recommendation", "soil type",
        "పంట సిఫార్సు", "ఏ పంట", "నేల రకం",
    ),
    "fertilizer": (
        "fertilizer", "fertiliser", "nutrient", "soil ph", "ఎరువు", "పోషకం",
    ),
    "irrigation": (
        "irrigation", "water my crop", "watering", "soil moisture", "నీటిపారుదల",
        "నీరు పెట్ట",
    ),
}

DESTINATIONS = {
    "disease": "disease",
    "weather": "weather",
    "crop": "crop",
    "fertilizer": "fertilizer",
    "irrigation": "irrigation",
    "chat": "chat",
}


def route_request(message):
    normalized = message.casefold()
    scores = {
        intent: sum(1 for phrase in phrases if phrase in normalized)
        for intent, phrases in INTENT_WORDS.items()
    }
    intent, score = max(scores.items(), key=lambda entry: entry[1])
    if not score:
        intent = "chat"
    return {
        "intent": intent,
        "destination": DESTINATIONS[intent],
        "message": message,
    }
