from flask import Blueprint, request
from api.responses import success, error
request
from api.services.stop_detection_service import classify_stop, detect_all_stops, get_all_stops

stop_bp = Blueprint("stops", __name__)


@stop_bp.route("/detect", methods=["POST"])
def detect_stops():

    result = detect_all_stops()

    return success(result)

@stop_bp.route("/", methods=["GET"])
def get_stops():
    stops = get_all_stops()
    return success(stops)

@stop_bp.route("/<string:stop_id>/classify", methods=["POST"])
def classify_stop_route(stop_id):

    data = request.get_json(silent=True) or {}

    category = data.get("category")
    reason_code = data.get("reason_code")
    classified_by = data.get("classified_by")

    if not category or not reason_code or not classified_by:
        return error(
            "category, reason_code and classified_by are required", 400
        )

    result = classify_stop(
        stop_id,
        category,
        reason_code,
        classified_by
    )
    if result is None:
        return error("Stop not found", 404)

    return success(result, code=201)