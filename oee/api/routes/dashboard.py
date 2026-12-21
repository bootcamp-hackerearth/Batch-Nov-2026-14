from flask import Blueprint, jsonify, request
from database import SessionLocal
from services.dashboard_service import get_stop_time_by_category

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/pareto", methods=["GET"])
def get_pareto_data():
    machine_id = request.args.get("machine_id")
    days = request.args.get("days", default=7, type=int)
    if not machine_id:
        return jsonify({
            "error": "machine_id is required"
        }), 400
    if days <= 0:
        return jsonify({
            "error": "days must be greater than 0"
        }), 400
    db = SessionLocal()
    try:
        results = get_stop_time_by_category(
            db, machine_id, days
        )
        return jsonify({
            "machine_id": machine_id,
            "days": days,
            "count": len(results),
            "pareto_data": results
        }), 200
    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 500

    finally:
        db.close()