from flask import Blueprint, request, jsonify

from api.responses import failure
from api.services.stop_pareto import generate_stop_pareto


dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/pareto", methods=["GET"])
def get_stop_pareto():

    machine_id = request.args.get("machine_id")
    days_value = request.args.get("days", "7")

    try:
        days = int(days_value)

    except ValueError:
        return failure(
            "days must be a positive integer",
            400
        )

    if days <= 0:
        return failure(
            "days must be greater than zero",
            400
        )

    results = generate_stop_pareto(
        machine_id=machine_id,
        days=days
    )

    return jsonify(results), 200