from flask import Blueprint, jsonify
from database import SessionLocal
from services.gap_service import (detect_data_gaps, get_all_data_gaps)

alerts_bp = Blueprint("alerts", __name__)

@alerts_bp.route("/data-gaps/detect", methods=["POST"])
def detect_gaps():
    db = SessionLocal()
    try:
        result = detect_data_gaps(db)
        return jsonify(result), 200
    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 500
    finally:
        db.close()


@alerts_bp.route("/data-gaps", methods=["GET"])
def get_gaps():
    db = SessionLocal()
    try:
        gaps = get_all_data_gaps(db)
        return jsonify({
            "count": len(gaps),
            "data_gaps": gaps
        }), 200
    finally:
        db.close()