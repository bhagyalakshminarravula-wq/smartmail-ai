import requests


WEATHER_CODES = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Rime fog", 51: "Light drizzle", 53: "Drizzle",
    55: "Heavy drizzle", 61: "Light rain", 63: "Rain", 65: "Heavy rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 80: "Rain showers",
    81: "Rain showers", 82: "Heavy rain showers", 95: "Thunderstorm",
    96: "Thunderstorm with hail", 99: "Thunderstorm with hail",
}


def get_weather(location):
    try:
        geo_response = requests.get(
            "https://geocoding-api.open-meteo.com/v1/search",
            params={"name": location, "count": 1, "language": "en", "format": "json"},
            timeout=12,
        )
        geo_response.raise_for_status()
        places = geo_response.json().get("results", [])
        if not places:
            raise ValueError("Location not found. Try a nearby town or district.")
        place = places[0]
        weather_response = requests.get(
            "https://api.open-meteo.com/v1/forecast",
            params={
                "latitude": place["latitude"],
                "longitude": place["longitude"],
                "current": "temperature_2m,relative_humidity_2m,precipitation,rain,weather_code",
                "daily": (
                    "weather_code,temperature_2m_max,temperature_2m_min,"
                    "precipitation_probability_max,precipitation_sum"
                ),
                "timezone": "auto",
                "forecast_days": 7,
            },
            timeout=12,
        )
        weather_response.raise_for_status()
        weather = weather_response.json()
    except requests.RequestException as exc:
        raise RuntimeError("Live weather is temporarily unavailable. Please try again.") from exc

    current = weather.get("current", {})
    daily = weather.get("daily", {})
    code = current.get("weather_code")
    rainfall = current.get("precipitation")
    alerts = []
    if code in {95, 96, 99}:
        alerts.append("Thunderstorms possible: avoid field work during lightning.")
    if isinstance(rainfall, (int, float)) and rainfall >= 5:
        alerts.append("Rain is currently reported: check drainage and delay irrigation.")
    if not alerts:
        alerts.append("No severe weather alert from the current conditions.")
    suggestions = []
    temperature = current.get("temperature_2m")
    forecast_rain = (daily.get("precipitation_sum") or [None])[0]
    if isinstance(temperature, (int, float)) and temperature >= 35:
        suggestions.append(
            "High temperatures are reported: check crop water stress and plan field work during cooler hours."
        )
    if isinstance(forecast_rain, (int, float)) and forecast_rain >= 10:
        suggestions.append(
            "Rain is forecast today: review drainage and defer irrigation until conditions are checked."
        )
    if not suggestions:
        suggestions.append(
            "Use the local forecast alongside field observations when planning irrigation and field work."
        )
    forecast = []
    for index, date in enumerate(daily.get("time", [])):
        daily_code = (daily.get("weather_code") or [None] * len(daily["time"]))[index]
        forecast.append({
            "date": date,
            "condition": WEATHER_CODES.get(daily_code, "Forecast"),
            "temperature_max_c": (daily.get("temperature_2m_max") or [None] * len(daily["time"]))[index],
            "temperature_min_c": (daily.get("temperature_2m_min") or [None] * len(daily["time"]))[index],
            "rainfall_mm": (daily.get("precipitation_sum") or [None] * len(daily["time"]))[index],
            "rain_probability_percent": (
                daily.get("precipitation_probability_max") or [None] * len(daily["time"])
            )[index],
        })
    return {
        "location": ", ".join(filter(None, [place.get("name"), place.get("admin1"), place.get("country")])),
        "temperature_c": current.get("temperature_2m"),
        "humidity_percent": current.get("relative_humidity_2m"),
        "rainfall_mm": rainfall,
        "forecast_rainfall_mm": (daily.get("precipitation_sum") or [None])[0],
        "rain_probability_percent": (daily.get("precipitation_probability_max") or [None])[0],
        "forecast": forecast,
        "condition": WEATHER_CODES.get(code, "Current conditions"),
        "observed_at": current.get("time"),
        "alerts": alerts,
        "farming_suggestions": suggestions,
        "source": "Open-Meteo",
    }
