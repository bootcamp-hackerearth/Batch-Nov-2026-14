from datetime import datetime, timedelta, timezone

from flask import Blueprint, current_app, request, jsonify

from api.models import Machine, StopEvent
from api.responses import failure
from api.services.stop_classification import classify_stop


stops_bp = Blueprint("stops", __name__)


def format_timestamp(value):
    if value is None:
        return None

    return value.isoformat() + "Z"


def serialize_stop(stop):
    return {
        "stop_id": stop.stop_id,
        "machine_id": stop.machine_id,
        "start_ts": format_timestamp(stop.start_ts),
        "end_ts": format_timestamp(stop.end_ts),
        "duration_s": stop.duration_s,
        "is_minor": stop.is_minor,
        "category": stop.category,
        "reason_code": stop.reason_code,
        "classified_by": stop.classified_by
    }


# GET /api/v1/stops
@stops_bp.route("", methods=["GET"])
def get_stops():

    machine_id = request.args.get("machine_id")
    unclassified = request.args.get(
        "unclassified", "false"
    ).lower()

    # Validate unclassified filter
    if unclassified not in ("true", "false"):
        return failure(
            "unclassified must be true or false",
            400
        )

    # Validate machine ID if provided
    if machine_id is not None:

        machine_id = machine_id.strip()

        if not machine_id:
            return failure(
                "machine_id cannot be empty",
                400
            )

        machine = Machine.query.filter_by(
            machine_id=machine_id
        ).first()

        if machine is None:
            return failure(
                "Unknown machine",
                404
            )

    query = StopEvent.query

    if machine_id is not None:
        query = query.filter_by(
            machine_id=machine_id
        )

    # Show only overdue, unclassified major stops
    if unclassified == "true":

        deadline = (
            datetime.now(timezone.utc).replace(tzinfo=None)
            - timedelta(
                minutes=current_app.config[
                    "CLASSIFY_DEADLINE_MINUTES"
                ]
            )
        )

        query = query.filter(
            StopEvent.end_ts.isnot(None),
            StopEvent.is_minor.is_(False),
            StopEvent.category.is_(None),
            StopEvent.end_ts <= deadline
        )

    stops = query.order_by(
        StopEvent.start_ts.desc()
    ).all()

    return jsonify([
        serialize_stop(stop)
        for stop in stops
    ]), 200


# POST /api/v1/stops/<stop_id>/classify
@stops_bp.route(
    "/<string:stop_id>/classify",
    methods=["POST"]
)
def classify_stop_route(stop_id):

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return failure(
            "Request body must be a JSON object",
            400
        )

    category = data.get("category")
    reason_code = data.get("reason_code")
    operator_id = data.get("operator_id")

    if not isinstance(category, str):
        return failure(
            "category is required",
            400
        )

    if not isinstance(reason_code, str) or not reason_code.strip():
        return failure(
            "reason_code is required",
            400
        )

    if not isinstance(operator_id, str) or not operator_id.strip():
        return failure(
            "operator_id is required",
            400
        )

    if category not in current_app.config["STOP_CATEGORIES"]:
        return failure(
            "Invalid stop category",
            422
        )

    stop = StopEvent.query.filter_by(
        stop_id=stop_id
    ).first()

    if stop is None:
        return failure(
            "Stop not found",
            404
        )

    error, status_code = classify_stop(
        stop,
        category,
        reason_code.strip(),
        operator_id.strip()
    )

    if error:
        return failure(
            error,
            status_code
        )

    return jsonify({
        "status": "classified",
        "stop_id": stop_id
    }), 200