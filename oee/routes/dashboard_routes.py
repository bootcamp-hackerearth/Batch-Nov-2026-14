from flask import Blueprint, jsonify, request
from werkzeug.exceptions import BadRequest

from crud import MachineRepo, StateRepo
from app.domain.pipeline import UnknownMachineError
from routes.utils import parse_ts
from services.stop_service import StopService

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/api/v1/dashboard")
states_bp = Blueprint("states", __name__, url_prefix="/api/v1/states")


@dashboard_bp.get("/pareto")
def get_pareto():
    try:
        days = int(request.args.get("days", 7))
    except ValueError:
        raise BadRequest("days must be an integer")
    now = parse_ts(request.args["as_of"], "as_of") if request.args.get("as_of") else None
    return jsonify(StopService().pareto(request.args.get("machine_id"), days, now))


@states_bp.get("/summary")
def states_summary():
    """T-08 evidence: rows, time span, parts and rows per state for each machine."""
    machine_id = request.args.get("machine_id")
    if machine_id:
        if MachineRepo().get(machine_id) is None:
            raise UnknownMachineError(machine_id)
        ids = [machine_id]
    else:
        ids = sorted(m.machine_id for m in MachineRepo().find())
    return jsonify([StateRepo().summary(mid) for mid in ids])