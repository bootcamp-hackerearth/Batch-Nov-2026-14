from flask import Blueprint, request, jsonify

from api.responses import failure
from api.services.alert_detection import get_data_gap_alerts


alerts_bp = Blueprint("alerts", __name__)


@alerts_bp.route("", methods=["GET"])
def get_alerts():

    alert_type = request.args.get("type")

    if alert_type and alert_type != "data_gap":
        return failure("Unsupported alert type", 400)

    alerts = get_data_gap_alerts()

    return jsonify(alerts), 200