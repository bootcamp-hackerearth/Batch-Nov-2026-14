
from flask import Blueprint, jsonify

from app.machine_config import MACHINE_CONFIG

machine_bp = Blueprint("machine", __name__)


@machine_bp.route("/api/v1/machines", methods=["GET"])
def get_machines():

    machines = [
        {
            "machine_id": machine_id,
            **details
        }
        for machine_id, details in MACHINE_CONFIG.items()
    ]

    return jsonify(machines), 200
