from datetime import date, datetime, timezone

from flask import request
from werkzeug.exceptions import BadRequest


def json_object() -> dict:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        raise BadRequest("request body must be a JSON object")
    return data


def optional_json() -> dict:
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def require_arg(name: str) -> str:
    value = request.args.get(name)
    if not value:
        raise BadRequest(f"query parameter '{name}' is required")
    return value


def parse_date(value, name: str) -> date:
    try:
        return date.fromisoformat(str(value))
    except ValueError:
        raise BadRequest(f"{name} must be a date like 2026-12-10")


def parse_ts(value, name: str) -> datetime:
    try:
        ts = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        raise BadRequest(f"{name} must be an ISO timestamp like 2026-12-10T00:30:00Z")
    return ts.replace(tzinfo=timezone.utc) if ts.tzinfo is None else ts.astimezone(timezone.utc)