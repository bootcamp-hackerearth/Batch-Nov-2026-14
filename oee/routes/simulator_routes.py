import math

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
    if not isinstance(blackout, dict):
        raise BadRequest("blackout must be a JSON object")
    allow_gaps = body.get("allow_gaps", True)
    if not isinstance(allow_gaps, bool):
        raise BadRequest("allow_gaps must be a boolean")
    if isinstance(body.get("hours", 1), bool):
        raise BadRequest("hours must be a positive number")
    if isinstance(body.get("seed", 42), bool):
        raise BadRequest("seed must be an integer")
    try:
        hours = float(body.get("hours", 1))
        seed = int(body.get("seed", 42))
        blackout_minutes = int(blackout.get("minutes", 0))
        if not math.isfinite(hours) or hours <= 0:
            raise BadRequest("hours must be greater than zero")
        if blackout_minutes < 0:
            raise BadRequest("blackout minutes must be non-negative")
        result = run_simulation(
            hours=hours,
            seed=seed,
            blackout_machine=blackout.get("machine_id"),
            blackout_minutes=blackout_minutes,
            allow_gaps=allow_gaps,
            start=parse_ts(body["start"], "start") if body.get("start") else None,
        )
    except (TypeError, ValueError) as exc:
        raise BadRequest(f"invalid simulator parameters: {exc}")
    return jsonify(result), 201


@bp.post("/reset")
def reset():
    reset_data()
    return jsonify(status="reset")