from flask import Flask
from flask_cors import CORS
from api.extensions import db
from api.errors import register_error_handlers

def create_app(config_object='config.DevelopmentConfig') -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_object)
    db.init_app(app)  # attach db to THIS app
    register_error_handlers(app)  # every error now returns JSON

  
    CORS(app, origins=app.config['CORS_ORIGINS'])


    from api.routes.trainees import trainees_bp
    from api.routes.batches import batches_bp
    app.register_blueprint(trainees_bp, url_prefix='/api/v1/trainees')
    app.register_blueprint(batches_bp, url_prefix='/api/v1/batches')
    return app
