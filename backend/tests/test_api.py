from io import BytesIO
from datetime import datetime, timezone
from bson import ObjectId
import unittest
from unittest.mock import patch

import jwt
from PIL import Image

from backend.app import create_app


class CollectionStub:
    def __init__(self):
        self.documents = []
        self.document = None

    def insert_one(self, document):
        self.documents.append(document)
        return type("InsertResult", (), {"inserted_id": document.get("_id", ObjectId())})()

    def find_one(self, query, projection=None):
        if self.document and all(self.document.get(key) == value for key, value in query.items()):
            return self.document
        return None

    def find(self, query, projection=None):
        return CursorStub([])


class CursorStub:
    def __init__(self, items):
        self.items = items

    def sort(self, key, direction):
        return self

    def limit(self, count):
        return self

    def __iter__(self):
        return iter(self.items)


class DatabaseStub:
    def __init__(self):
        self.recommendations = CollectionStub()
        self.disease_reports = CollectionStub()
        self.chat_history = CollectionStub()
        self.weather_history = CollectionStub()
        self.crop_records = CollectionStub()
        self.farmer_profiles = CollectionStub()
        self.feedback = CollectionStub()


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = create_app()
        cls.app.config.update(
            TESTING=True,
            JWT_SECRET_KEY="test-secret-key-0123456789-32bytes",
            GEMINI_API_KEY="",
        )
        cls.client = cls.app.test_client()
        cls.token = jwt.encode(
            {"sub": "507f1f77bcf86cd799439011"},
            "test-secret-key-0123456789-32bytes",
            algorithm="HS256",
        )

    def setUp(self):
        self.database = DatabaseStub()
        self.database_patch = patch("backend.common.get_database", return_value=self.database)
        self.database_patch.start()
        self.addCleanup(self.database_patch.stop)
        self.headers = {"Authorization": f"Bearer {self.token}"}

    def test_protected_route_rejects_missing_token(self):
        response = self.client.post("/api/irrigation/recommend", json={"soil_moisture_percent": 20})
        self.assertEqual(response.status_code, 401)

    def test_irrigation_uses_rain_forecast_to_postpone_watering(self):
        response = self.client.post(
            "/api/irrigation/recommend",
            headers=self.headers,
            json={"soil_moisture_percent": 10, "forecast_rainfall_mm": 8},
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("postpone irrigation", response.get_json()["action"])
        self.assertEqual(len(self.database.recommendations.documents), 1)

    def test_irrigation_rejects_out_of_range_moisture(self):
        response = self.client.post(
            "/api/irrigation/recommend",
            headers=self.headers,
            json={"soil_moisture_percent": 120},
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.database.recommendations.documents, [])

    def test_crop_recommendation_requires_field_details(self):
        response = self.client.post(
            "/api/crop/recommend",
            headers=self.headers,
            json={"location": "Warangal"},
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("Soil type", response.get_json()["error"])

    def test_crop_agent_reports_unavailable_without_gemini_key(self):
        response = self.client.post(
            "/api/crop/recommend",
            headers=self.headers,
            json={
                "soil_type": "Loamy",
                "soil_ph": 6.5,
                "temperature_c": 28,
                "humidity_percent": 60,
                "rainfall_mm": 700,
                "location": "Warangal",
            },
        )
        self.assertEqual(response.status_code, 503)
        self.assertIn("GEMINI_API_KEY", response.get_json()["error"])

    def test_disease_agent_does_not_invent_result_without_gemini_key(self):
        image = BytesIO()
        Image.new("RGB", (16, 16), color="green").save(image, format="PNG")
        image.seek(0)
        response = self.client.post(
            "/api/disease/analyze",
            headers=self.headers,
            data={"image": (image, "leaf.png", "image/png")},
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 503)
        self.assertIn("GEMINI_API_KEY", response.get_json()["error"])

    def test_weather_requires_a_location(self):
        response = self.client.get("/api/weather", headers=self.headers)
        self.assertEqual(response.status_code, 400)

    def test_weather_returns_live_agent_result(self):
        weather_result = {
            "location": "Warangal, Telangana, India",
            "temperature_c": 31,
            "humidity_percent": 60,
            "rainfall_mm": 0,
            "forecast_rainfall_mm": 4,
            "rain_probability_percent": 20,
            "condition": "Partly cloudy",
            "alerts": ["No severe weather alert from the current conditions."],
            "source": "Open-Meteo",
        }
        with patch("backend.routes.weather.get_weather", return_value=weather_result):
            response = self.client.get(
                "/api/weather?location=Warangal",
                headers=self.headers,
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["temperature_c"], 31)
        self.assertEqual(len(self.database.weather_history.documents), 1)

    def test_coordinator_routes_requests_to_specialist_tools(self):
        response = self.client.post(
            "/api/agent/route",
            headers=self.headers,
            json={"message": "What is the weather and rainfall forecast?"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["destination"], "weather")

    def test_chat_history_returns_empty_for_new_farmer(self):
        response = self.client.get("/api/chat/history", headers=self.headers)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["items"], [])

    def test_owner_can_download_a_pdf_disease_report(self):
        report_id = ObjectId()
        self.database.disease_reports.document = {
            "_id": report_id,
            "user_id": "507f1f77bcf86cd799439011",
            "crop": "Tomato",
            "created_at": datetime.now(timezone.utc),
            "result": {
                "status": "possible_match",
                "possible_disease": "Example review result",
                "confidence": 0.73,
                "visible_symptoms": ["Spots on the leaf"],
                "preventive_measures": ["Verify with an extension officer"],
            },
        }
        response = self.client.get(
            f"/api/disease/reports/{report_id}/download",
            headers=self.headers,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, "application/pdf")
        self.assertTrue(response.data.startswith(b"%PDF"))


if __name__ == "__main__":
    unittest.main()
