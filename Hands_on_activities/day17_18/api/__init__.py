from flask import Flask, jsonify, url_for
from config import DevelopmentConfig, ProductionConfig, TestConfig
from api.errors import register_error_handlers


def create_app(config_object: str | type | None = None) -> Flask:
    app = Flask(__name__)

    if config_object is None:
        config_object = DevelopmentConfig

    # Instantiate if a class or string path is provided so @property checks run
    if isinstance(config_object, str):
        mapping = {
            'config.DevelopmentConfig': DevelopmentConfig,
            'config.TestConfig': TestConfig,
            'config.ProductionConfig': ProductionConfig,
        }
        cls = mapping.get(config_object)
        if cls is not None:
            app.config.from_object(cls())
        else:
            app.config.from_object(config_object)
    elif isinstance(config_object, type):
        app.config.from_object(config_object())
    else:
        app.config.from_object(config_object)

    register_error_handlers(app)

    # Health check route (Assignment 1 Stretch)
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({'status': 'ok'}), 200

    # Register Blueprints using shared API_PREFIX from config (Assignment 4 Stretch)
    api_prefix: str = app.config.get('API_PREFIX', '/api/v1').rstrip('/')

    from api.routes.trainees import trainees_bp
    from api.routes.batches import batches_bp

    app.register_blueprint(trainees_bp, url_prefix=f'{api_prefix}/trainees')
    app.register_blueprint(batches_bp, url_prefix=f'{api_prefix}/batches')

    return app


# --- Assignment 1 & Assignment 4 Verification Notes ---
#
# Assignment 1 (Debug Mode Observation):
# - With `flask run --debug`: editing the return dict and saving immediately triggered
#   `* Detected change in ..., reloading`, serving the updated JSON on refresh.
# - Without `--debug`: editing and saving the file did NOT reload the server; refreshing
#   the browser continued serving the stale response until manually restarted.
#
# Assignment 1 (Independent App Instances Proof):
#   app_dev = create_app('config.DevelopmentConfig')
#   app_test = create_app('config.TestConfig')
#   assert app_dev.config['TESTING'] is False and app_test.config['TESTING'] is True
#
# Reflection (Assignment 1):
# Building independent app instances matters whenever running automated `pytest` tests
# with `app.test_client()` against an in-memory test database (`TestConfig`) while
# keeping the local development server (`DevelopmentConfig`) isolated and untouched.
#
# Assignment 4 (`url_for` Prefix Independence Proof):
#   With API_PREFIX='/api/v1': url_for('trainees.get_trainee', trainee_id=7) -> '/api/v1/trainees/7'
#   With API_PREFIX='/api/v2': url_for('trainees.get_trainee', trainee_id=7) -> '/api/v2/trainees/7'
#
# Assignment 4 (Blueprint-scoped hook proof):
#   Hitting GET /api/v1/trainees prints `[TRAINEES HOOK] GET /api/v1/trainees`.
#   Hitting GET /api/v1/batches does NOT print anything because `before_request` was
#   attached only to `trainees_bp`, not `batches_bp` or the global `app`.
#
# Assignment 4 Stretch (Shared API_PREFIX):
#   Reading `API_PREFIX` from `app.config` prevents version drift across multiple
#   Blueprints—bumping `/api/v1` to `/api/v2` in one config setting updates every
#   resource prefix simultaneously without hunting through multiple registration lines.
#
# Reflection (Assignment 4):
# Renaming a Blueprint's internal URL segment (for example, changing `'/<int:trainee_id>'`
# to `'/members/<int:trainee_id>'`) or moving a Blueprint to a subdomain/subpath would
# silently break every hardcoded `'/api/v1/trainees/7'` string across templates, redirects,
# and tests, whereas `url_for('trainees.get_trainee', trainee_id=7)` resolves the updated
# path automatically.