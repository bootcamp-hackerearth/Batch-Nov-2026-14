from flask import Blueprint

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/pareto", methods=["GET"])
def get_pareto():
    return {
        "message": "Dashboard Pareto endpoint"
    }