from typing import Optional

from flask import Flask, jsonify
from sqlalchemy import text

import models  # noqa: F401  (registers the tables)
from app.config import Settings
from extensions import db


def create_app(database_url: Optional[str] = None) -> Flask:
    app = Flask(__name__)
    settings = Settings()
    app.config["SETTINGS"] = settings
    app.config["SQLALCHEMY_DATABASE_URI"] = database_url or settings.DATABASE_URL
    db.init_app(app)
    with app.app_context():
        db.create_all()

    from routes import register_routes
    register_routes(app)

    @app.get("/health")
    def health():
        try:
            db.session.execute(text("SELECT 1"))
        except Exception as exc:
            return jsonify(status="error", detail=str(exc)), 503
        return jsonify(status="ok")

    return app


if __name__ == "__main__":
    create_app().run(debug=True, port=5000)