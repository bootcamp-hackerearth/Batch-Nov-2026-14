from flask import Blueprint, jsonify, request
from werkzeug.exceptions import BadRequest

from routes.utils import json_object, parse_ts
from services.stop_service import StopService

bp = Blueprint("stops", __name__, url_prefix="/api/v1/stops")


@bp.get("")
def list_stops():
    unclassified = request.args.get("unclassified", "").lower() == "true"
    now = parse_ts(request.args["as_of"], "as_of") if request.args.get("as_of") else None
    return jsonify(StopService().list_stops(request.args.get("machine_id"), unclassified, now))


@bp.post("/<stop_id>/classify")
def classify(stop_id):
    body = json_object()
    for field in ("category", "reason_code", "operator_id"):
        if field not in body:
            raise BadRequest(f"{field} is required")
        if not isinstance(body[field], str) or not body[field].strip():
            raise BadRequest(f"{field} must be a non-empty string")
    stop = StopService().classify(stop_id, body["category"], body["reason_code"],
                                  body["operator_id"])
    return jsonify(status="classified", stop=stop)