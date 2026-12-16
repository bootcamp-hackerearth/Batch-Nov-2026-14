from datetime import date

from flask import Blueprint, request, jsonify

from api.models import Machine
from api.responses import failure
from api.services.oee_calculation import generate_oee


oee_bp = Blueprint("oee", __name__)


@oee_bp.route("", methods=["GET"])
def get_oee():

    machine_id = request.args.get("machine_id")
    from_date = request.args.get("from")
    to_date = request.args.get("to")

    if not machine_id or not from_date or not to_date:
        return failure(
            "machine_id, from and to are required",
            400
        )

    try:
        start_date = date.fromisoformat(from_date)
        end_date = date.fromisoformat(to_date)

    except ValueError:
        return failure(
            "Dates must use YYYY-MM-DD format",
            400
        )

    if start_date > end_date:
        return failure(
            "from date cannot be after to date",
            400
        )

    machine = Machine.query.filter_by(
        machine_id=machine_id
    ).first()

    if machine is None:
        return failure("Unknown machine", 404)

    try:
        records = generate_oee(
            machine,
            start_date,
            end_date
        )

    except ValueError as error:
        return failure(str(error), 400)

    result = []

    for record in records:
        result.append({
            "machine_id": record.machine_id,
            "shift_date": record.shift_date.isoformat(),
            "shift": record.shift,
            "planned_min": float(record.planned_min),
            "run_min": float(record.run_min),
            "total_count": record.total_count,
            "good_count": record.good_count,
            "availability": round(float(record.availability) * 100, 1),
            "performance": round(float(record.performance) * 100, 1),
            "quality": round(float(record.quality) * 100, 1),
            "oee": round(float(record.oee) * 100, 1)
        })

    return jsonify(result), 200