from flask import Flask
from config import Config
from .extensions import db
from api.routes.machine_routes import machine_bp
from api import models
from api.routes.ingestion_routes import ingestion_bp
from api.routes.stop_routes import stop_bp
from api.routes.data_gap_routes import data_gap_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    
    app.register_blueprint(machine_bp, url_prefix="/api/" )
    app.register_blueprint(ingestion_bp,url_prefix="/api/v1/ingest")
    app.register_blueprint(stop_bp , url_prefix="/api/v1/stops")
    app.register_blueprint(data_gap_bp,url_prefix="/api/v1/data-gaps")
    
    with app.app_context():
        # print("Database:", db.engine.url.database)
        # print("Tables:", list(db.metadata.tables.keys()))

        db.create_all()

        # print("Creation completed")

    return app