from flask import Blueprint, jsonify
from werkzeug.exceptions import BadRequest

from routes.utils import optional_json, parse_ts
from services.sim_service import reset_data, run_simulation

bp = Blueprint("simulator", __name__, url_prefix="/api/v1/simulator")


@bp.post("/run")
def run():
    """Body (all optional): {"hours":1,"seed":42,"allow_gaps":true,
    "blackout":{"machine_id":"M2","minutes":20},"start":"2026-12-10T00:30:00Z"}"""
    body = optional_json()
    blackout = body.get("blackout") or {}
    try:
        result = run_simulation(
            hours=float(body.get("hours", 1)), seed=int(body.get("seed", 42)),
            blackout_machine=blackout.get("machine_id"),
            blackout_minutes=int(blackout.get("minutes", 0)),
            allow_gaps=bool(body.get("allow_gaps", True)),
            start=parse_ts(body["start"], "start") if body.get("start") else None)
    except (TypeError, ValueError) as exc:
        raise BadRequest(f"invalid simulator parameters: {exc}")
    return jsonify(result), 201


@bp.post("/reset")
def reset():
    reset_data()
    return jsonify(status="reset")