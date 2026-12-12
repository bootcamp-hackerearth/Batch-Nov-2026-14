from flask import Flask
from config import Config
from .extensions import db

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    from api import models

    with app.app_context():
        # print("Database:", db.engine.url.database)
        # print("Tables:", list(db.metadata.tables.keys()))

        db.create_all()

        # print("Creation completed")

    return app