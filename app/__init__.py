
import os

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()


from app.routes.machine_routes import machine_bp
from app.routes.ingest_routes import ingest_bp
from app.routes.oee_routes import oee_bp
from app.routes.stop_routes import stop_bp




def create_app():

    app = Flask(__name__)
    

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        f"mysql+pymysql://{os.getenv('DB_USER')}:"
        f"{os.getenv('DB_PASSWORD')}@"
        f"{os.getenv('DB_HOST')}:"
        f"{os.getenv('DB_PORT')}/"
        f"{os.getenv('DB_NAME')}"
    )

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    app.register_blueprint(machine_bp)
    app.register_blueprint(ingest_bp)
    app.register_blueprint(oee_bp)
    app.register_blueprint(stop_bp)

    return app
