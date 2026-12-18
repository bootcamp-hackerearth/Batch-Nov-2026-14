    
from flask import Blueprint, request
from api.responses import success, error

from ..services.ingestion_services import ingest_reading

ingestion_bp = Blueprint("ingestion", __name__)


@ingestion_bp.route("/states", methods=["POST"])
def ingest_states():
    readings = request.get_json(silent=True)

    if not isinstance(readings, dict):
        return error("Expected a JSON object", 400)

    result = ingest_reading(readings)

    message = "Reading accepted" if result["accepted"] else "Reading rejected"

    return success(result, message=message, code=202)
