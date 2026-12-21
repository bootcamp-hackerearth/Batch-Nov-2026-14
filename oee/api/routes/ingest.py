from flask import Blueprint, jsonify, request
from database import SessionLocal
from services.ingest_service import (
    process_machine_readings,
    UnknownMachineError
)
ingest_bp = Blueprint("ingest", __name__)

@ingest_bp.route("/states", methods=["POST"])
def ingest_states():
    readings = request.get_json(silent=True)
    if not isinstance(readings, list):
        return jsonify({
            "error": "Request body must be a JSON array"
        }), 400
    db = SessionLocal()
    try:
        result = process_machine_readings(db, readings)
        return jsonify(result), 202
    except UnknownMachineError as e:
        return jsonify({
            "error": str(e)
        }), 422
    except ValueError as e:
        return jsonify({
            "error": str(e)
        }), 400
    except Exception:
        return jsonify({
            "error": "Failed to process machine readings"
        }), 500
    finally:
        db.close()