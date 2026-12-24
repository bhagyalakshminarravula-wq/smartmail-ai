import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ROOT_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "local-development-key-change-me")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "local-jwt-key-change-me")
    JWT_ALGORITHM = "HS256"
    JWT_EXPIRY_HOURS = 24
    MONGODB_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017/")
    MONGODB_DATABASE = os.getenv("MONGODB_DATABASE", "agrosmart")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
    CROP_MODEL_PATH = os.getenv("CROP_MODEL_PATH", "")
    MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "8"))
    UPLOAD_FOLDER = ROOT_DIR / os.getenv("UPLOAD_FOLDER", "uploads")
    ALLOWED_IMAGE_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
