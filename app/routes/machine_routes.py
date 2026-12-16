
from flask import Blueprint, jsonify

from app.models import Machine


machine_bp = Blueprint("machine", __name__)


@machine_bp.route("/api/v1/machines", methods=["GET"])
def get_machines():

    machines = Machine.query.order_by(
        Machine.machine_id
    ).all()

    return jsonify([
        machine.to_dict()
        for machine in machines
    ]), 200
