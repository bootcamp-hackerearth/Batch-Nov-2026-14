from flask import jsonify
from werkzeug.exceptions import HTTPException

from domain.classify import (InvalidCategoryError, MinorStopError, OpenStopError,
                             StopNotFoundError)
from domain.pipeline import UnknownMachineError
from crud import MachineConflictError
from extensions import db
from services.oee_service import NoDataError


def register_error_handlers(app):
    def reply(status: int, code: str, message: str):
        return jsonify(error=message, code=code), status

    @app.errorhandler(UnknownMachineError)       # ingest turns this into 422 itself
    def unknown_machine(e):
        return reply(404, "unknown_machine", f"unknown machine: {e}")

    @app.errorhandler(MachineConflictError)
    def machine_conflict(e):
        return reply(409, "machine_in_use", f"machine has related records: {e}")

    @app.errorhandler(StopNotFoundError)
    def stop_missing(e):
        return reply(404, "stop_not_found", f"stop not found: {e}")

    @app.errorhandler(NoDataError)
    def no_data(e):
        return reply(404, "no_data", str(e))

    @app.errorhandler(MinorStopError)
    def minor(e):
        return reply(409, "minor_stop", str(e))

    @app.errorhandler(OpenStopError)
    def open_stop(e):
        return reply(409, "stop_open", str(e))

    @app.errorhandler(InvalidCategoryError)
    def bad_category(e):
        return reply(422, "invalid_category", f"invalid category: {e}")

    @app.errorhandler(HTTPException)
    def http_error(e):
        return reply(e.code, e.name.lower().replace(" ", "_"), e.description)

    @app.errorhandler(Exception)
    def unexpected(e):
        db.session.rollback()
        app.logger.exception(e)
        return reply(500, "internal_error", str(e))