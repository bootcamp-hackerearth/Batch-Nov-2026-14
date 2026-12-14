from flask import Blueprint

stops_bp = Blueprint("stops", __name__)

@stops_bp.route("", methods=["GET"])
def list_stops():
    return {
        "message": "Stops listing endpoint"
    }

@stops_bp.route("/<int:stop_id>/classify", methods=["POST"])
def classify_stop(stop_id):
    return {
        "message": "Stop classification endpoint",
        "stop_id": stop_id
    }