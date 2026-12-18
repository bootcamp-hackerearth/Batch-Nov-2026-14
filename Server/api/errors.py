import logging

from flask import jsonify
from sqlalchemy.exc import SQLAlchemyError
from werkzeug.exceptions import HTTPException

from api.extensions import db

logger = logging.getLogger(__name__)


def register_error_handlers(app):

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        # 404, 405, 400 etc. -> JSON instead of HTML
        return jsonify({"error": error.description}), error.code

    @app.errorhandler(SQLAlchemyError)
    def handle_db_error(error):
        db.session.rollback()
        logger.exception("Database error")
        return jsonify({"error": "Database error"}), 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        db.session.rollback()
        logger.exception("Unhandled error")
        return jsonify({"error": "Internal server error"}), 500
