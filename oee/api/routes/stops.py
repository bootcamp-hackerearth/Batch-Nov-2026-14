from flask import Blueprint, jsonify, request
from database import SessionLocal
from services.stop_service import (detect_and_store_stops, get_stop_records)
from services.classification_service import(classify_stop, StopNotFoundError, MinorStopError,
            AlreadyClassifiedError, InvalidCategoryError,
            InvalidOperatorError, InvalidReasonCodeError)

stops_bp = Blueprint("stops", __name__)

@stops_bp.route("/detect", methods=["POST"])
def detect_stops():
    db = SessionLocal()
    try:
        result = detect_and_store_stops(db)
        return jsonify({
            "message": "Stop detection completed",
            "detected": result["detected"],
            "open_stops": result["open_stops"] # needs review
        }), 200
    except Exception:
        return jsonify({"error": "Failed to detect stops"}), 500
    finally:
        db.close()


@stops_bp.route("/", methods=["GET"])
def list_stops():
    machine_id = request.args.get("machine_id")
    unclassified = request.args.get("unclassified", "false").lower() == "true"
    db = SessionLocal()
    try:
        stops = get_stop_records(db, machine_id = machine_id, unclassified = unclassified)
        return jsonify({
            "count": len(stops),
            "stops": stops
        }), 200
    except Exception:
        return jsonify({"error": "Failed to retrieve stops"}), 500
    finally:
        db.close()

@stops_bp.route("/<int:stop_id>/classify", methods=["POST"])
def classify_stop_route(stop_id):
    db = SessionLocal()
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error":"Request body required"}), 400
        result = classify_stop(
            db = db,
            stop_id = stop_id,
            category = data.get("category"),
            reason_code = data.get("reason_code"),
            operator_id = data.get("operator_id")
        )
        return jsonify({
            "message": "Stop classified successfully",
            "data": result
        }), 200
    except StopNotFoundError as e:
        return jsonify({"error": str(e)}), 404
    except (MinorStopError, AlreadyClassifiedError) as e:
        return jsonify({"error": str(e)}), 409
    except (InvalidOperatorError, InvalidCategoryError, InvalidReasonCodeError) as e:
        return jsonify({"error": str(e)}), 400
    finally:
        db.close()