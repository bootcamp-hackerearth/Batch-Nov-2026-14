
from flask import Blueprint, jsonify, request
from datetime import date

from app.routes.ingest_routes import shift_aggregator
from app.machine_config import MACHINE_CONFIG

oee_bp = Blueprint("oee", __name__)


@oee_bp.route("/api/v1/oee", methods=["GET"])
def get_oee_reports():

    machine_id = request.args.get("machine_id")
    from_date = request.args.get("from")
    to_date = request.args.get("to")

    # Validate machine ID
    if machine_id and machine_id not in MACHINE_CONFIG:
        return jsonify({"error": "Machine not found"}), 404

    try:
        from_date = date.fromisoformat(from_date) if from_date else None
        to_date = date.fromisoformat(to_date) if to_date else None

        if from_date and to_date and from_date > to_date:
            return jsonify({
                "error": "From date cannot be after to date"
            }), 400

        reports = shift_aggregator.get_all_oee_reports(
            machine_id=machine_id,
            from_date=from_date,
            to_date=to_date
        )

        for report in reports:
            report["shift_date"] = report["shift_date"].isoformat()

        return jsonify({"reports": reports}), 200

    except ValueError:
        return jsonify({
            "error": "Invalid date format. Use YYYY-MM-DD"
        }), 400
