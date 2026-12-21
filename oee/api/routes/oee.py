from flask import Blueprint, jsonify, request
from database import SessionLocal
from database_models import OeeShift
from services.oee_service import calculate_oee
from datetime import date

oee_bp = Blueprint("oee", __name__)

@oee_bp.route("/calculate", methods=["POST"])
def calculate_oee_route():
    db = SessionLocal()
    try:
        result = calculate_oee(db)
        return jsonify(result), 200
    except Exception as error:
        return jsonify({"error": str(error)}), 500
    finally:
        db.close()


@oee_bp.route("/", methods=["GET"])
def get_oee_records():
    db = SessionLocal()
    try:
        machine_id = request.args.get("machine_id")
        from_date = request.args.get("from")
        to_date = request.args.get("to")
        if not machine_id or not from_date or not to_date:
            return jsonify({
                "error": "machine_id, from and to parameters are required"
            }), 400
        try:
            start_date = date.fromisoformat(from_date)
            end_date = date.fromisoformat(to_date)
        except ValueError:
            return jsonify({
                "error": "Dates must be in YYYY-MM-DD format"
            }), 400
        if start_date > end_date:
            return jsonify({
                "error": "from date cannot be later than to date"
            }), 400
        records = (
            db.query(OeeShift)
            .filter(
                OeeShift.machine_id == machine_id,
                OeeShift.shift_date >= start_date,
                OeeShift.shift_date <= end_date
            )
            .order_by(OeeShift.shift_date.asc(), OeeShift.shift.asc())
            .all()
        )
        results = []
        for record in records:
            results.append({
                "machine_id": record.machine_id,
                "shift_date": record.shift_date.isoformat(),
                "shift": record.shift,
                "planned_min": float(record.planned_min),
                "run_min": float(record.run_min),
                "total_count": record.total_count,
                "good_count": record.good_count,
                "availability": float(record.availability),
                "performance": float(record.performance),
                "quality": float(record.quality),
                "oee": float(record.oee)
            })
        return jsonify({
            "count": len(results),
            "oee_records": results
        }), 200

    finally:
        db.close()