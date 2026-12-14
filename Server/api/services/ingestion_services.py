
from datetime import datetime

from api.extensions import db
from api.models import Machine, MachineReading


VALID_STATES = {"RUN", "STOP", "PLANNED_STOP", "OFF", "UNKNOWN"}


def validate_reading(reading):

    if not isinstance(reading, dict):
        return False

    required_fields = {"machine_id", "ts", "state", "total_count"}

    if not required_fields.issubset(reading):
        return False

    if not isinstance(reading["machine_id"], str) or not reading["machine_id"]:
        return False

    if reading["state"] not in VALID_STATES:
        return False

    if type(reading["total_count"]) is not int or reading["total_count"] < 0:
        return False

    try:
        datetime.fromisoformat(reading["ts"])
    except (ValueError, TypeError):
        return False

    return True


def ingest_reading(reading):

    if not validate_reading(reading):
        return {"accepted": 0, "rejected": 1}

    try:
        machine_id = reading["machine_id"]

        machine = db.session.get(Machine, machine_id)

        if machine is None:
            return {"accepted": 0, "rejected": 1}

        machine_reading = MachineReading(
            machine_id=machine_id,
            ts=datetime.fromisoformat(reading["ts"]),
            state=reading["state"],
            total_count=reading["total_count"]
        )

        db.session.add(machine_reading)
        db.session.commit()

        return {"accepted": 1, "rejected": 0}

    except Exception:
        db.session.rollback()
        raise