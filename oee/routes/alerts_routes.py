from flask import Blueprint, jsonify, request

from crud import AlertRepo, CounterEventRepo, GapRepo
from routes.utils import optional_json, parse_ts
from services.ingest_service import IngestService

bp = Blueprint("alerts", __name__, url_prefix="/api/v1")



@bp.get("/alerts")
def list_alerts():
    rows = AlertRepo().find_alerts(request.args.get("type"), request.args.get("machine_id"))
    return jsonify([r.to_dict() for r in rows])


@bp.post("/alerts/check")
def check_alerts():
    """T-06. Optional body {"now": "2026-12-10T01:00:00Z"} makes the demo repeatable."""
    body = optional_json()
    now = parse_ts(body["now"], "now") if body.get("now") else None
    raised = IngestService().check_silence(now)
    return jsonify(raised=len(raised), alerts=raised)


@bp.get("/gaps")
def list_gaps():
    out = []
    for g in GapRepo().for_machine(request.args.get("machine_id")):
        d = g.to_dict()
        d["duration_s"] = (g.end_ts - g.start_ts).total_seconds()
        out.append(d)
    return jsonify(out)


@bp.get("/counter-events")
def list_counter_events():
    machine_id = request.args.get("machine_id")
    rows = CounterEventRepo().find(machine_id=machine_id) if machine_id else CounterEventRepo().find()
    return jsonify([r.to_dict() for r in rows])