from flask import Flask
from api.routes.ingest import ingest_bp
from api.routes.stops import stops_bp
from api.routes.alerts import alerts_bp
from api.routes.oee import oee_bp
from api.routes.dashboard import dashboard_bp
from api.routes.counters import counters_bp

def create_app():
    app  = Flask(__name__)

    # register api blueprints
    app.register_blueprint(
        ingest_bp,
        url_prefix="/api/v1/ingest"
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
        oee_bp,
        url_prefix="/api/v1/oee"
    )

    app.register_blueprint(
        dashboard_bp,
        url_prefix="/api/v1/dashboard"
    )

    app.register_blueprint(
        counters_bp,
        url_prefix="/api/v1/counters"
    )

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)