from flask import Flask

def create_app(
    config_object: str = "config.DevelopmentConfig"
) -> Flask:

    app = Flask(__name__)

    app.config.from_object(config_object)

    from api.routes.ingest import ingest_bp
    from api.routes.oee import oee_bp
    from api.routes.stops import stops_bp
    from api.routes.alerts import alerts_bp
    from api.routes.dashboard import dashboard_bp

    app.register_blueprint(
        ingest_bp,
        url_prefix="/api/v1/ingest"
    )

    app.register_blueprint(
        oee_bp,
        url_prefix="/api/v1/oee"
    )

    app.register_blueprint(
        stops_bp,
        url_prefix="/api/v1/stops"
    )

    app.register_blueprint(
        alerts_bp,
        url_prefix="/api/v1/alerts"
    )

    app.register_blueprint(
        dashboard_bp,
        url_prefix="/api/v1/dashboard"
    )

    return app