from flask import Blueprint

alerts_bp = Blueprint("alerts", __name__)

@alerts_bp.route("", methods=["GET"])
def get_alerts():
    return {
        "message": "Alerts endpoint"
    }