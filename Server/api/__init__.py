from flask import Flask
from config import Config
from .extensions import db,migrate
from api.routes.machine_routes import machine_bp
from api import models
from api.routes.ingestion_routes import ingestion_bp
from api.routes.stop_routes import stop_bp
from api.routes.data_gap_routes import data_gap_bp
from api.models.quality_reading import QualityReading
from api.routes.quality_routes import quality_bp
from api.routes.oee_routes import oee_bp
from api.errors import register_error_handlers
from flask_cors import CORS
from api.routes.shift_oee_routes import shift_oee_bp

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app)
    
    db.init_app(app)
    migrate.init_app(app, db)
    register_error_handlers(app)
    
    app.register_blueprint(machine_bp, url_prefix="/api/" )
    app.register_blueprint(ingestion_bp,url_prefix="/api/v1/ingest")
    app.register_blueprint(stop_bp , url_prefix="/api/v1/stops")
    app.register_blueprint(data_gap_bp,url_prefix="/api/v1/data-gaps")
    app.register_blueprint(quality_bp , url_prefix="/api/v1/quality")
    app.register_blueprint(oee_bp , url_prefix="/api/v1/oee/")

    app.register_blueprint(
        shift_oee_bp,
        url_prefix="/api/v1/shift-oee"
    )
    
    with app.app_context():
        # print("Database:", db.engine.url.database)
        # print("Tables:", list(db.metadata.tables.keys()))

        db.create_all()

        # print("Creation completed")

    return app