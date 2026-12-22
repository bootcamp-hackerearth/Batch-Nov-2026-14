def register_routes(app):
    from routes.alerts_routes import bp as alerts_bp
    from routes.dashboard_routes import dashboard_bp, states_bp
    from routes.errors import register_error_handlers
    from routes.ingest_routes import bp as ingest_bp
    from routes.machine_routes import bp as machines_bp
    from routes.oee_routes import bp as oee_bp
    from routes.simulator_routes import bp as simulator_bp
    from routes.stops_routes import bp as stops_bp

    for bp in (
        ingest_bp,
        machines_bp,
        oee_bp,
        stops_bp,
        alerts_bp,
        dashboard_bp,
        states_bp,
        simulator_bp,
    ):
        app.register_blueprint(bp)
    register_error_handlers(app)