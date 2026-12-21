from flask import Blueprint, jsonify, request
from database import SessionLocal
from services.counter_service import get_counter_events

counters_bp = Blueprint("counters", __name__)

@counters_bp.route("/", methods=["GET"])
def get_counters():
    machine_id = request.args.get("machine_id")
    db = SessionLocal()
    try:
        result = get_counter_events(
            db,
            machine_id
        )
        return jsonify(result), 200
    except Exception as error:

        return jsonify({
            "error": str(error)
        }), 500
    finally:
        db.close()