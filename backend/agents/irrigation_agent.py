def recommend_irrigation(data):
    moisture = data["soil_moisture_percent"]
    rain = data.get("forecast_rainfall_mm")
    if moisture <= 20:
        action = "Check root-zone moisture and irrigate soon if the crop is not waterlogged."
    elif moisture <= 40:
        action = "Monitor the root zone; plan irrigation if moisture continues to fall."
    else:
        action = "No immediate irrigation indicated by the supplied moisture reading."
    if isinstance(rain, (int, float)) and rain >= 5:
        action = "Rain is forecast; postpone irrigation and recheck soil moisture afterward."
    return {
        "action": action,
        "soil_moisture_percent": moisture,
        "forecast_rainfall_mm": rain,
        "guidance": "Check moisture at crop root depth; needs vary by crop, soil, and growth stage.",
        "source": "Rule-based guidance from farmer-supplied readings",
    }
