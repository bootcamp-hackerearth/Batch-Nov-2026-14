import os
from flask import Flask

def create_app(config_object: str | None = None) -> Flask:
    app = Flask(__name__)

    config_name = config_object or "config.DevelopmentConfig"
    app.config.from_object(config_name)

    if config_name == "config.ProductionConfig":
        app.config["DATABASE_URL"] = os.environ["DATABASE_URL"]

    from api.routes.home import home_bp
    from api.routes.trainees import trainees_bp
    from api.routes.batches import batches_bp

    app.register_blueprint(home_bp)
    app.register_blueprint(trainees_bp, url_prefix="/api/v1/trainees")
    app.register_blueprint(batches_bp, url_prefix="/api/v1/batches")

    return app