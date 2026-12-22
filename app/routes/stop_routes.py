from flask import Blueprint, request, jsonify
from datetime import datetime

from app import db
from app.models import StopEvent
from app.machine_config import MACHINE_CONFIG
from app.services.stop_classification import (
    classify_stop,
    get_unclassified_stops,
    ALLOWED_CATEGORIES
)

stop_bp = Blueprint("stop", __name__)


def stop_to_dict(stop):
    return {
        "stop_id": stop.stop_id,
        "machine_id": stop.machine_id,
        "start_ts": stop.start_ts,
        "end_ts": stop.end_ts,
        "duration_s": stop.duration_s,
        "is_minor": stop.is_minor,
        "category": stop.category,
        "reason_code": stop.reason_code,
        "classified_by": stop.classified_by,
        "classified_at": stop.classified_at
    }


def serialize_stop(stop):
    result = stop.to_dict()
    return result


@stop_bp.route("/api/v1/stops/<stop_id>/classify", methods=["POST"])
def classify_stop_route(stop_id):

    stop = db.session.get(StopEvent, stop_id)

    if not stop:
        return jsonify({"error": "Stop event not found"}), 404
    

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400

    category = data.get("category")
    reason_code = data.get("reason_code")
    operator_id = data.get("operator_id")

    if not isinstance(operator_id, str) or not operator_id.strip():
        return jsonify({"error": "Operator ID is required"}), 400

    if not isinstance(reason_code, str) or not reason_code.strip():
        return jsonify({"error": "Reason code is required"}), 400

    if category not in ALLOWED_CATEGORIES:
        return jsonify({"error": "Invalid stop category"}), 422

    if stop.duration_s < 300:
        return jsonify({
            "error": "Minor stops do not require classification"
        }), 409

    stop_data = stop_to_dict(stop)
    classified_at = datetime.now()

    try:
        classify_stop(
            stop_data,
            category,
            reason_code.strip(),
            operator_id.strip(),
            classified_at
        )

        stop.category = stop_data["category"]
        stop.reason_code = stop_data["reason_code"]
        stop.classified_by = stop_data["classified_by"]
        stop.classified_at = classified_at

        db.session.commit()

        return jsonify({
            "message": "Stop classified successfully",
            "stop": serialize_stop(stop)
        }), 200

    except ValueError as error:
        db.session.rollback()
        return jsonify({"error": str(error)}), 400

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "Failed to classify stop"
        }), 500


@stop_bp.route("/api/v1/stops/unclassified", methods=["GET"])
def get_unclassified_stops_route():

    stops = StopEvent.query.all()

    stop_data = [stop_to_dict(stop) for stop in stops]

    unclassified = get_unclassified_stops(
        stop_data,
        datetime.now()
    )

    response = []

    for item in unclassified:
        item["start_ts"] = item["start_ts"].isoformat()
        item["end_ts"] = item["end_ts"].isoformat()

        if item.get("classified_at"):
            item["classified_at"] = item["classified_at"].isoformat()

        response.append(item)

    return jsonify({
        "unclassified_stops": response
    }), 200


@stop_bp.route("/api/v1/stops", methods=["GET"])
def get_all_stops_route():

    machine_id = request.args.get("machine_id")
    unclassified = request.args.get("unclassified", "false").lower()

    if unclassified not in ["true", "false"]:
        return jsonify({
            "error": "unclassified must be true or false"
        }), 400

    if machine_id and machine_id not in MACHINE_CONFIG:
        return jsonify({"error": "Machine not found"}), 404

    query = StopEvent.query

    if machine_id:
        query = query.filter_by(machine_id=machine_id)

    stops = query.order_by(StopEvent.start_ts.desc()).all()

    if unclassified == "true":
        stop_data = [stop_to_dict(stop) for stop in stops]

        unclassified_data = get_unclassified_stops(
            stop_data,
            datetime.now()
        )

        response = []

        for item in unclassified_data:
            item["start_ts"] = item["start_ts"].isoformat()
            item["end_ts"] = item["end_ts"].isoformat()

            if item.get("classified_at"):
                item["classified_at"] = item["classified_at"].isoformat()

            response.append(item)

    else:
        response = [serialize_stop(stop) for stop in stops]

    return jsonify({"stops": response}), 200
