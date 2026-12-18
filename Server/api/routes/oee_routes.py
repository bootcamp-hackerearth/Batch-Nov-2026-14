from flask import Blueprint
from api.responses import success


from api.services.oee_service import calculate_oee

oee_bp = Blueprint("oee", __name__)


@oee_bp.route("/calculate", methods=["POST"])
def calculate_oee_route():
    result = calculate_oee()
    return success(result)
