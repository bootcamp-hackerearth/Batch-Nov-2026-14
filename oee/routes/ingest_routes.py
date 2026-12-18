from flask import Blueprint, jsonify, request
from werkzeug.exceptions import BadRequest

from app.domain.pipeline import UnknownMachineError
from services.ingest_service import IngestService

bp = Blueprint("ingest", __name__, url_prefix="/api/v1/ingest")


@bp.post("/states")
def ingest_states():
    body = request.get_json(silent=True)
    if not isinstance(body, list):
        raise BadRequest("request body must be a JSON array of records")
    try:
        result = IngestService().ingest(body)
    except UnknownMachineError as exc:
        return jsonify(error=f"unknown machine: {exc}", code="unknown_machine"), 422
    return jsonify(result), 202