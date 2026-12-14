    
from flask import Blueprint, request, jsonify
from ..services.ingestion_services import ingest_readings

ingestion_bp = Blueprint("ingestion", __name__)


@ingestion_bp.route("/states", methods=["POST"])
def ingest_states():
    readings = request.get_json()

    if not isinstance(readings, list):
        return jsonify({"error": "Expected a JSON array"}), 400

    result = ingest_readings(readings)

    return jsonify(result), 202
