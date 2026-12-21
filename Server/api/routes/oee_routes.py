from flask import Blueprint
from api.responses import success,error


from api.services.oee_service import calculate_oee, get_all_oee, get_oee_by_machine

oee_bp = Blueprint("oee", __name__)


@oee_bp.route("/calculate", methods=["POST"])
def calculate_oee_route():
    result = calculate_oee()
    return success(result)


@oee_bp.route("/", methods=["GET"])
def get_all_oee_route():
    result = get_all_oee()
    return success(result)


# GET: OEE by machine ID
@oee_bp.route("/<string:machine_id>", methods=["GET"])
def get_oee_by_machine_route(machine_id):
    result = get_oee_by_machine(machine_id)

    if result is None:
        return error("OEE record not found", 404)

    return success(result)