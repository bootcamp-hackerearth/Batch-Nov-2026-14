from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from database_models import Machine, MachineStateTS
# from services.gap_service import detect_data_gaps

VALID_STATES = {
    "RUN",
    "STOP",
    "PLANNED_STOP",
    "OFF",
    "UNKNOWN"
}

class UnknownMachineError(Exception):
    pass

def process_machine_readings(db: Session, readings: list):
    if not isinstance(readings, list):
        raise ValueError("Request data must be a JSON array")
    registered_machines = set(
        db.scalars(select(Machine.machine_id)).all()
    )
    machine_records = []
    rejected = 0
    for reading in readings:
        if not isinstance(reading, dict):
            rejected += 1
            continue
        machine_id = reading.get("machine_id")
        timestamp = reading.get("ts")
        state = reading.get("state")
        total_count = reading.get("total_count")
        if not all([machine_id, timestamp, state]):
            rejected += 1
            continue
        if machine_id not in registered_machines:
            raise UnknownMachineError(
                f"Unknown machine: {machine_id}"
            )
        if state not in VALID_STATES:
            rejected += 1
            continue
        if (
            isinstance(total_count, bool)
            or not isinstance(total_count, int)
            or total_count < 0
        ):
            rejected += 1
            continue
        try:
            parsed_timestamp = datetime.fromisoformat(timestamp)
            if parsed_timestamp.tzinfo is None:
                rejected += 1
                continue
            parsed_timestamp = (
                parsed_timestamp
                .astimezone(timezone.utc)
                .replace(tzinfo=None)
            )
        except (ValueError, TypeError):
            rejected += 1
            continue
        machine_records.append(
            MachineStateTS(
                machine_id=machine_id,
                ts=parsed_timestamp,
                state=state,
                total_count=total_count
            )
        )
    try:
        db.add_all(machine_records)
        db.commit()
        # gap_result = detect_data_gaps(db)
    except Exception:
        db.rollback()
        raise
    return {
        "accepted": len(machine_records),
        "rejected": rejected,
        # "data_gaps_detected": gap_result["total_gaps_detected"],
        # "new_gaps_saved": gap_result["new_gaps_saved"]
    }
