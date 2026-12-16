
from flask import Blueprint, request, jsonify
from datetime import datetime

from app.routes.ingest_routes import completed_stop_events
from app.machine_config import MACHINE_CONFIG
from app.services.stop_classification import (
    classify_stop,
    get_unclassified_stops,
    ALLOWED_CATEGORIES
)


stop_bp = Blueprint("stop", __name__)


@stop_bp.route(
    "/api/v1/stops/<stop_id>/classify",
    methods=["POST"]
)
def classify_stop_route(stop_id):

    # 1. Find the completed stop
    stop_event = completed_stop_events.get(stop_id)

    if not stop_event:
        return jsonify({
            "error": "Stop event not found"
        }), 404

    # 2. Read classification details
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Invalid JSON data"
        }), 400

    category = data.get("category")
    reason_code = data.get("reason_code")
    operator_id = data.get("operator_id")

    # 3. Validate operator ID
    if not isinstance(operator_id, str) or not operator_id.strip():
        return jsonify({
            "error": "Operator ID is required"
        }), 400

    # 4. Validate reason code
    if not isinstance(reason_code, str) or not reason_code.strip():
        return jsonify({
            "error": "Reason code is required"
        }), 400

    # 5. Validate category
    if category not in ALLOWED_CATEGORIES:
        return jsonify({
            "error": "Invalid stop category"
        }), 422

    # 6. Minor stops cannot be classified
    if stop_event["duration_s"] < 300:
        return jsonify({
            "error": "Minor stops do not require classification"
        }), 409

    # 7. Get current classification time
    classified_at = datetime.now()

    try:
        # 8. Apply business logic
        result = classify_stop(
            stop_event,
            category,
            reason_code.strip(),
            operator_id.strip(),
            classified_at
        )

        # 9. Convert datetime values for JSON
        response = result.copy()
        response["start_ts"] = result["start_ts"].isoformat()
        response["end_ts"] = result["end_ts"].isoformat()

        return jsonify({
            "message": "Stop classified successfully",
            "stop": response
        }), 200

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400


@stop_bp.route(
    "/api/v1/stops/unclassified",
    methods=["GET"]
)
def get_unclassified_stops_route():

    current_time = datetime.now()

    stops = get_unclassified_stops(
        list(completed_stop_events.values()),
        current_time
    )

    response = []

    for stop in stops:
        stop_data = stop.copy()

        stop_data["start_ts"] = stop["start_ts"].isoformat()
        stop_data["end_ts"] = stop["end_ts"].isoformat()

        response.append(stop_data)

    return jsonify({
        "unclassified_stops": response
    }), 200


@stop_bp.route(
    "/api/v1/stops",
    methods=["GET"]
)
def get_all_stops_route():

    machine_id = request.args.get("machine_id")
    unclassified = request.args.get("unclassified", "false").lower()

    if unclassified not in ["true", "false"]:
        return jsonify({
            "error": "unclassified must be true or false"
        }), 400

    # Validate machine ID
    if machine_id and machine_id not in MACHINE_CONFIG:
        return jsonify({
            "error": "Machine not found"
        }), 404

    stops = list(completed_stop_events.values())

    # Filter by machine
    if machine_id:
        stops = [
            stop for stop in stops
            if stop["machine_id"] == machine_id
        ]

    # Filter unclassified stops
    if unclassified == "true":
        stops = get_unclassified_stops(
            stops,
            datetime.now()
        )

    response = []

    for stop in stops:
        stop_data = stop.copy()

        stop_data["start_ts"] = stop["start_ts"].isoformat()
        stop_data["end_ts"] = stop["end_ts"].isoformat()

        response.append(stop_data)

    return jsonify({
        "stops": response
    }), 200
