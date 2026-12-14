from flask import Blueprint, jsonify
from api.services.machine_service import get_all_machines, get_all_readings

machine_bp = Blueprint("machines", __name__)

@machine_bp.route("/machines", methods=["GET"])
def get_machines():
    machines = get_all_machines()
    return jsonify(machines), 200


@machine_bp.route("/machines_Data", methods=["GET"])
def get_readings():
    readings = get_all_readings()
    return jsonify(readings), 200
