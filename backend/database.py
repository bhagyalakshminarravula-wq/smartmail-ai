from threading import Lock

from pymongo import MongoClient

from backend.config import Config

_client = None
_database = None
_lock = Lock()


def get_database():
    global _client, _database
    if _database is not None:
        return _database
    with _lock:
        if _database is None:
            client = MongoClient(Config.MONGODB_URI, serverSelectionTimeoutMS=3000)
            client.admin.command("ping")
            database = client[Config.MONGODB_DATABASE]
            database.users.create_index("email", unique=True)
            database.farmer_profiles.create_index("user_id", unique=True)
            database.crop_records.create_index([("user_id", 1), ("created_at", -1)])
            database.disease_reports.create_index([("user_id", 1), ("created_at", -1)])
            database.recommendations.create_index([("user_id", 1), ("created_at", -1)])
            database.feedback.create_index([("user_id", 1), ("created_at", -1)])
            database.weather_history.create_index([("user_id", 1), ("created_at", -1)])
            database.chat_history.create_index([("user_id", 1), ("created_at", -1)])
            _client, _database = client, database
    return _database
