
from flask import Blueprint, jsonify

from api.services.quality_service import calculate_quality, get_quality_data

quality_bp = Blueprint("quality", __name__)

@quality_bp.route("/", methods=["GET"])
def get_quality_route():

    result = get_quality_data()
    return jsonify(result), 200

@quality_bp.route("/calculate", methods=["POST"])
def calculate_quality_route():

    try:
        result = calculate_quality()
        return jsonify(result), 200

    except Exception as error:
        return jsonify({
            "error": str(error)
        }), 500

