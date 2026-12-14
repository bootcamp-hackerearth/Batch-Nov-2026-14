from flask import Blueprint

ingest_bp = Blueprint("ingest", __name__)

@ingest_bp.route("/states", methods=["POST"])
def ingest_states():
    return {
        "message": "Machine state ingestion endpoint"
    }