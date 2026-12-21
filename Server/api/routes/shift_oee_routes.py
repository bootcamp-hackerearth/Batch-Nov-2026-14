
from datetime import date

from flask import Blueprint, request

from api.responses import success, error
from api.services.shift_service import calculate_shift_oee


shift_oee_bp = Blueprint("shift_oee", __name__)


@shift_oee_bp.route("/calculate", methods=["GET"])
def calculate_shift_oee_route():

    machine_id = request.args.get("machine_id")
    shift_name = request.args.get("shift_name")
    shift_date = request.args.get("shift_date")

    if not machine_id or not shift_name or not shift_date:
        return error(
            "machine_id, shift_name and shift_date are required",
            400
        )

    if shift_name not in ("A", "B", "C"):
        return error("Invalid shift name", 400)

    try:
        shift_date = date.fromisoformat(shift_date)
    except ValueError:
        return error("Invalid date. Use YYYY-MM-DD", 400)

    result = calculate_shift_oee(
        machine_id,
        shift_name,
        shift_date
    )

    if "message" in result and "oee" not in result:
        return error(result["message"], 404)

    return success(result, message="Shift OEE calculated successfully")
