from datetime import datetime, timedelta, timezone

from flask import Blueprint, jsonify, request
from werkzeug.exceptions import BadRequest

from routes.utils import json_object, parse_date, require_arg
from services.oee_service import OeeService

bp = Blueprint("oee", __name__, url_prefix="/api/v1/oee")


@bp.get("")
def get_oee():
    machine_id = require_arg("machine_id")
    to_d = parse_date(request.args["to"], "to") if request.args.get("to") \
        else datetime.now(timezone.utc).date()
    from_d = parse_date(request.args["from"], "from") if request.args.get("from") \
        else to_d - timedelta(days=7)
    if from_d > to_d:
        raise BadRequest("'from' must be earlier than or equal to 'to'")
    return jsonify(OeeService().get_range(machine_id, from_d, to_d))


@bp.post("/calculate")
def calculate():
    body = json_object()
    if "machine_id" not in body or "date" not in body:
        raise BadRequest("machine_id and date are required")
    partial = body.get("partial", True)
    if not isinstance(partial, bool):
        raise BadRequest("partial must be a boolean")
    shift = body.get("shift")
    if shift is not None and shift not in ("A", "B", "C"):
        raise BadRequest("shift must be A, B or C")
    results = OeeService().calculate_day(body["machine_id"], parse_date(body["date"], "date"),
                                         shift, partial)
    return jsonify([r.to_dict() for r in results])