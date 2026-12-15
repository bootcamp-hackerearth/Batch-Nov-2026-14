from flask import Blueprint, jsonify
from api.services.stop_detection_service import detect_all_stops, get_all_stops

stop_bp = Blueprint("stops", __name__)


@stop_bp.route("/detect", methods=["POST"])
def detect_stops():

    result = detect_all_stops()

    return jsonify(result), 200

@stop_bp.route("/", methods=["GET"])
def get_stops():
    stops = get_all_stops()
    return jsonify(stops), 200