from flask import Flask, jsonify, send_from_directory
from flask import render_template
from pymongo.errors import PyMongoError

from backend.config import Config, ROOT_DIR
from backend.routes.auth import auth_bp
from backend.routes.crop import crop_bp
from backend.routes.disease import disease_bp
from backend.routes.recommendations import recommendations_bp
from backend.routes.weather import weather_bp


def create_app():
    app = Flask(
        __name__,
        static_folder="../frontend",
        static_url_path="",
        template_folder="../templates",
    )
    app.config.from_object(Config)
    app.config["MAX_CONTENT_LENGTH"] = Config.MAX_UPLOAD_MB * 1024 * 1024
    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)

    app.register_blueprint(auth_bp)
    app.register_blueprint(crop_bp)
    app.register_blueprint(disease_bp)
    app.register_blueprint(weather_bp)
    app.register_blueprint(recommendations_bp)

    @app.get("/")
    def index():
        return render_template("home.html")

    @app.get("/app")
    def dashboard():
        return send_from_directory(app.static_folder, "index.html")

    @app.get("/static/<path:filename>")
    def public_static(filename):
        return send_from_directory(ROOT_DIR / "static", filename)

    @app.errorhandler(PyMongoError)
    def database_error(error):
        app.logger.error("MongoDB request failed: %s", error)
        return jsonify({"error": "Database is unavailable. Check your MongoDB connection."}), 503

    @app.errorhandler(413)
    def upload_too_large(_error):
        return jsonify({"error": f"Image exceeds the {Config.MAX_UPLOAD_MB} MB upload limit."}), 413

    @app.get("/api/health")
    def health():
        from backend.database import get_database

        get_database().command("ping")
        return jsonify({"status": "ok", "database": "connected"})

    return app


app = create_app()


if __name__ == "__main__":
    import os

    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "false").lower() == "true",
    )
