from datetime import datetime, timezone

from flask import Blueprint, current_app, request, jsonify
from sqlalchemy.exc import IntegrityError

from api.extensions import db
from api.models import Machine, MachineStateTS, CounterEvent
from api.responses import failure

from api.services.stop_detection import process_stop_transition
from api.services.data_gap_detection import detect_data_gap


ingest_bp = Blueprint("ingest", __name__)


def parse_timestamp(value):

    if not isinstance(value, str):
        return None

    try:
        timestamp = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )
    except ValueError:
        return None

    if timestamp.tzinfo is None:
        return None

    # Convert timestamp to UTC
    # MySQL DATETIME stores the UTC value without timezone info
    return timestamp.astimezone(
        timezone.utc
    ).replace(tzinfo=None)


def validate_ingest_payload(data):

    if not isinstance(data, list) or not data:
        return None, "Request body must be a non-empty JSON array"

    readings = []
    seen = set()

    for index, item in enumerate(data):

        if not isinstance(item, dict):
            return None, f"Reading at position {index} must be a JSON object"

        machine_id = item.get("machine_id")
        timestamp = parse_timestamp(item.get("ts"))
        state = item.get("state")
        total_count = item.get("total_count")
        good_count = item.get("good_count")

        if not isinstance(machine_id, str) or not machine_id.strip():
            return None, f"Invalid machine_id at position {index}"

        if timestamp is None:
            return None, f"Invalid timestamp at position {index}"

        if state not in current_app.config["MACHINE_STATES"]:
            return None, f"Invalid machine state at position {index}"

        if type(total_count) is not int or total_count < 0:
            return None, f"Invalid total_count at position {index}"

        if type(good_count) is not int or good_count < 0:
            return None, f"Invalid good_count at position {index}"

        if good_count > total_count:
            return None, f"good_count cannot exceed total_count at position {index}"

        key = (machine_id, timestamp)

        if key in seen:
            return None, "Duplicate machine and timestamp in batch"

        seen.add(key)

        readings.append({
            "machine_id": machine_id,
            "ts": timestamp,
            "state": state,
            "total_count": total_count,
            "good_count": good_count
        })

    return readings, None


@ingest_bp.route("/states", methods=["POST"])
def ingest_states():

    data = request.get_json(silent=True)

    readings, error = validate_ingest_payload(data)

    if error:
        return failure(error, 400)

    # Check whether all machines exist
    machine_ids = {
        reading["machine_id"] for reading in readings
    }

    existing_machines = db.session.query(
        Machine.machine_id
    ).filter(
        Machine.machine_id.in_(machine_ids)
    ).all()

    existing_machine_ids = {
        row[0] for row in existing_machines
    }

    unknown_machines = machine_ids - existing_machine_ids

    if unknown_machines:
        return failure(
            f"Unknown machine IDs: {', '.join(sorted(unknown_machines))}",
            422
        )

    # Process readings in timestamp order
    readings.sort(
        key=lambda item: (item["machine_id"], item["ts"])
    )

    try:

        for reading in readings:

            # Find the previous reading for this machine
            previous_reading = MachineStateTS.query.filter(
                MachineStateTS.machine_id == reading["machine_id"],
                MachineStateTS.ts < reading["ts"]
            ).order_by(
                MachineStateTS.ts.desc()
            ).first()

            # Detect missing machine readings
            if previous_reading is not None:

                detect_data_gap(
                    machine_id=reading["machine_id"],
                    previous_ts=previous_reading.ts,
                    current_ts=reading["ts"]
                )

            # Process stop transitions
            if previous_reading is not None:

                process_stop_transition(
                    machine_id=reading["machine_id"],
                    previous_state=previous_reading.state,
                    current_state=reading["state"],
                    timestamp=reading["ts"]
                )

            # Save the new machine reading
            state_record = MachineStateTS(
                machine_id=reading["machine_id"],
                ts=reading["ts"],
                state=reading["state"],
                total_count=reading["total_count"],
                good_count=reading["good_count"]
            )

            db.session.add(state_record)

            # Detect counter reset
            if (
                previous_reading is not None
                and reading["total_count"] < previous_reading.total_count
            ):

                counter_event = CounterEvent(
                    machine_id=reading["machine_id"],
                    ts=reading["ts"],
                    event="counter_reset"
                )

                db.session.add(counter_event)

        db.session.commit()

    except IntegrityError:

        db.session.rollback()

        return failure(
            "A reading with the same machine and timestamp already exists",
            409
        )

    return jsonify({
        "accepted": len(readings),
        "rejected": 0
    }), 202