
from flask import Blueprint, request, jsonify

from api.services.oee_service import calculate_oee

oee_bp = Blueprint("oee", __name__)


@oee_bp.route("/calculate", methods=["POST"])
def calculate_oee_route():
    result = calculate_oee()
    return jsonify(result), 200