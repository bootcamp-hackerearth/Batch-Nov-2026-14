from decimal import Decimal, InvalidOperation
from typing import Optional

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError
from werkzeug.exceptions import BadRequest, Conflict

from domain.pipeline import UnknownMachineError
from crud import MachineRepo
from extensions import db
from routes.utils import parse_ts, require_arg

bp = Blueprint("machines", __name__, url_prefix="/api/v1/machines")


def _machine_values(data: dict, machine_id: Optional[str] = None) -> dict:
    if machine_id is None and "machine_id" not in data:
        raise BadRequest("machine_id is required")
    if "line_id" not in data:
        raise BadRequest("line_id is required")
    if "ideal_cycle_s" not in data:
        raise BadRequest("ideal_cycle_s is required")

    requested_id = data.get("machine_id", machine_id)
    if machine_id is not None and requested_id != machine_id:
        raise BadRequest("machine_id cannot be changed")
    if not isinstance(requested_id, str) or not requested_id.strip() or len(requested_id) > 64:
        raise BadRequest("machine_id must be a non-empty string of at most 64 characters")

    line_id = data["line_id"]
    if not isinstance(line_id, str) or not line_id.strip() or len(line_id) > 64:
        raise BadRequest("line_id must be a non-empty string of at most 64 characters")

    cycle = data["ideal_cycle_s"]
    if isinstance(cycle, bool):
        raise BadRequest("ideal_cycle_s must be a positive number")
    try:
        ideal_cycle_s = Decimal(str(cycle))
    except (InvalidOperation, ValueError):
        raise BadRequest("ideal_cycle_s must be a positive number")
    if not ideal_cycle_s.is_finite() or ideal_cycle_s <= 0:
        raise BadRequest("ideal_cycle_s must be a positive number")

    opc_endpoint = data.get("opc_endpoint")
    if opc_endpoint is not None and (
        not isinstance(opc_endpoint, str) or len(opc_endpoint) > 255
    ):
        raise BadRequest("opc_endpoint must be a string of at most 255 characters or null")

    return {
        "machine_id": requested_id.strip(),
        "line_id": line_id.strip(),
        "ideal_cycle_s": ideal_cycle_s,
        "opc_endpoint": opc_endpoint,
    }


@bp.post("")
def create_machine():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise BadRequest("request body must be a JSON object")
    values = _machine_values(data)
    repo = MachineRepo()
    if repo.get(values["machine_id"]) is not None:
        raise Conflict(f"machine already exists: {values['machine_id']}")
    try:
        machine = repo.create(**values)
    except IntegrityError as exc:
        db.session.rollback()
        raise Conflict(f"machine already exists: {values['machine_id']}") from exc
    return jsonify(machine.to_dict()), 201


@bp.get("")
def list_machines():
    return jsonify([machine.to_dict() for machine in MachineRepo().find()])


@bp.get("/<machine_id>")
def get_machine(machine_id: str):
    machine = MachineRepo().get(machine_id)
    if machine is None:
        raise UnknownMachineError(machine_id)
    return jsonify(machine.to_dict())


@bp.put("/<machine_id>")
def update_machine(machine_id: str):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise BadRequest("request body must be a JSON object")
    repo = MachineRepo()
    machine = repo.get(machine_id)
    if machine is None:
        raise UnknownMachineError(machine_id)
    values = _machine_values(data, machine_id)
    updated = repo.update(
        machine,
        values["line_id"],
        values["ideal_cycle_s"],
        values["opc_endpoint"],
    )
    return jsonify(updated.to_dict())


@bp.delete("/<machine_id>")
def delete_machine(machine_id: str):
    repo = MachineRepo()
    machine = repo.get(machine_id)
    if machine is None:
        raise UnknownMachineError(machine_id)
    repo.delete(machine)
    return "", 204


@bp.get("/<machine_id>/states")
def machine_states_with_details(machine_id: str):
    start = parse_ts(require_arg("from"), "from")
    end = parse_ts(require_arg("to"), "to")
    if start > end:
        raise BadRequest("'from' must be earlier than or equal to 'to'")

    repo = MachineRepo()
    if repo.get(machine_id) is None:
        raise UnknownMachineError(machine_id)
    rows = repo.find_with_states(machine_id, start, end)
    return jsonify([
        {"machine": machine.to_dict(), "state": state.to_dict()}
        for machine, state in rows
    ])
