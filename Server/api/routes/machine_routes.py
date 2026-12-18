from flask import Blueprint
from api.responses import success

from api.services.machine_service import get_all_machines, get_all_readings

machine_bp = Blueprint("machines", __name__)

@machine_bp.route("/machines", methods=["GET"])
def get_machines():
    machines = get_all_machines()
    return success(machines)


@machine_bp.route("/machines_Data", methods=["GET"])
def get_readings():
    readings = get_all_readings()
    return success(readings)
