
from flask import Blueprint
from api.responses import success


from api.services.quality_service import calculate_quality, get_quality_data

quality_bp = Blueprint("quality", __name__)

@quality_bp.route("/", methods=["GET"])
def get_quality_route():

    result = get_quality_data()
    return success(result)

@quality_bp.route("/calculate", methods=["POST"])
def calculate_quality_route():

    result = calculate_quality()
    return success(result)

