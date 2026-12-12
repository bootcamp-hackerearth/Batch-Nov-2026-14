from api.routes.trainees import trainees_bp
from api.routes.batches import batches_bp
from flask import Flask, jsonify
from dotenv import load_dotenv

load_dotenv()

def create_app(config_object: str = "config.DevelopmentConfig") -> Flask:
    app = Flask(__name__)
    if config_object:
        app.config.from_object(config_object)
    @app.route("/", methods=["GET"])
    def home():
        return jsonify({"message": "Hello from Flask App Factory!"})
    app.register_blueprint(trainees_bp, url_prefix="/api/v1/trainees")
    app.register_blueprint(batches_bp, url_prefix="/api/v1/batches")
    return app
