
from flask import Blueprint, request, jsonify
from datetime import datetime

from app import db
from app.models import MachineReading, StopEvent
from app.machine_config import MACHINE_CONFIG
from app.services.counter_tracking import CounterTracker
from app.services.shift_aggregation import ShiftAggregator
from app.services.data_gap import DataGapDetector
from app.services.stop_detection import StopDetector
from app.services.planned_stop import PlannedStopDetector


ingest_bp = Blueprint("ingest", __name__)


# Create service objects once
counter_tracker = CounterTracker()
shift_aggregator = ShiftAggregator()
data_gap_detector = DataGapDetector()
stop_detector = StopDetector()
planned_stop_detector = PlannedStopDetector()

# Track whether counter state has been restored
counter_tracker_restored = False


def restore_counter_tracker():

    global counter_tracker_restored

    if not counter_tracker_restored:
        counter_tracker.restore_state()
        counter_tracker_restored = True
        print("CounterTracker state restored from database")


def validate_reading(reading):

    if not isinstance(reading, dict):
        return "Each reading must be a JSON object"

    required_fields = [
        "machine_id",
        "ts",
        "state",
        "total_count",
        "rejected_count"
    ]

    for field in required_fields:
        if field not in reading:
            return f"Missing field: {field}"

    machine_id = reading["machine_id"]

    if not isinstance(machine_id, str) or not machine_id.strip():
        return "Invalid machine_id"

    if machine_id not in MACHINE_CONFIG:
        return "Machine not found"

    state = reading["state"]

    if not isinstance(state, str):
        return "Invalid machine state"

    if state not in ["RUN", "STOP", "PLANNED_STOP"]:
        return "Invalid machine state"

    total_count = reading["total_count"]

    if (
        not isinstance(total_count, int)
        or isinstance(total_count, bool)
        or total_count < 0
    ):
        return "Invalid total_count"

    rejected_count = reading["rejected_count"]

    if (
        not isinstance(rejected_count, int)
        or isinstance(rejected_count, bool)
        or rejected_count < 0
    ):
        return "Invalid rejected_count"

    if rejected_count > total_count:
        return "Rejected count cannot exceed total count"

    timestamp = reading["ts"]

    if not isinstance(timestamp, str) or not timestamp.strip():
        return "Invalid timestamp"

    try:
        datetime.fromisoformat(timestamp)
    except ValueError:
        return "Invalid timestamp"

    return None


def save_reading(reading):

    machine_reading = MachineReading(
        machine_id=reading["machine_id"],
        timestamp=datetime.fromisoformat(reading["ts"]),
        state=reading["state"],
        total_count=reading["total_count"],
        rejected_count=reading["rejected_count"]
    )

    db.session.add(machine_reading)


def save_stop_event(event):

    stop = StopEvent(
        stop_id=event["stop_id"],
        machine_id=event["machine_id"],
        start_ts=event["start_ts"],
        end_ts=event["end_ts"],
        duration_s=event["duration_s"],
        is_minor=event["is_minor"]
    )

    db.session.add(stop)


def process_reading(reading):

    # 1. Data gap detection and recovery
    closed_gap = data_gap_detector.process_reading(reading)

    major_stop = None
    planned_stop = None

    if closed_gap:

        stop_detector.reset_after_gap(reading)
        planned_stop_detector.reset_after_gap(reading)
        counter_tracker.reset_after_gap(reading)

        shift_aggregator.add_data_gap(closed_gap)

    else:

        # 2. Unexpected stop detection
        completed_stop = stop_detector.process_reading(reading)

        if completed_stop:

            shift_aggregator.add_major_stop(completed_stop)

            # Save completed stop to MySQL
            save_stop_event(completed_stop)

            major_stop = completed_stop

        # 3. Planned stop detection
        completed_planned_stop = planned_stop_detector.process_reading(
            reading
        )

        if completed_planned_stop:
            shift_aggregator.add_planned_stop(completed_planned_stop)
            planned_stop = completed_planned_stop

    # 4. Counter tracking
    counter_result = counter_tracker.process_reading(reading)

    # 5. Shift-wise production aggregation
    shift_result = shift_aggregator.process_reading(
        reading,
        counter_result
    )

    # Prepare API response
    shift_response = shift_result.copy()

    shift_response["shift_date"] = (
        shift_result["shift_date"].strftime("%Y-%m-%d")
    )

    if counter_result["counter_reset"]:
        counter_result["counter_reset"]["ts"] = (
            counter_result["counter_reset"]["ts"].isoformat()
        )

    if major_stop:
        major_stop["start_ts"] = major_stop["start_ts"].isoformat()
        major_stop["end_ts"] = major_stop["end_ts"].isoformat()

    if planned_stop:
        planned_stop["start_ts"] = planned_stop["start_ts"].isoformat()
        planned_stop["end_ts"] = planned_stop["end_ts"].isoformat()

    return {
        "message": "Machine reading processed successfully",
        "counter_result": counter_result,
        "shift_result": shift_response,
        "closed_gap": closed_gap,
        "major_stop": major_stop,
        "planned_stop": planned_stop
    }


@ingest_bp.route("/api/v1/ingest/states", methods=["POST"])
def ingest_machine_state():

    # Restore counter state once after Flask starts
    restore_counter_tracker()

    data = request.get_json(silent=True)

    # Handle batch readings
    if isinstance(data, list):

        if not data:
            return jsonify({
                "error": "Reading list cannot be empty"
            }), 400

        accepted = 0
        rejected = []

        for index, reading in enumerate(data):

            error = validate_reading(reading)

            if error:
                rejected.append({
                    "index": index,
                    "error": error
                })
                continue

            try:
                save_reading(reading)

                process_reading(reading)

                shift_aggregator.save_to_database()

                db.session.commit()

                accepted += 1

            except ValueError as error:
                db.session.rollback()

                rejected.append({
                    "index": index,
                    "error": str(error)
                })

            except Exception:
                db.session.rollback()

                rejected.append({
                    "index": index,
                    "error": "Failed to save or process reading"
                })

        return jsonify({
            "accepted": accepted,
            "rejected": len(rejected),
            "rejected_readings": rejected
        }), 202

    # Handle single reading
    error = validate_reading(data)

    if error:
        status_code = 404 if error == "Machine not found" else 400

        return jsonify({
            "error": error
        }), status_code

    try:
        save_reading(data)

        result = process_reading(data)

        shift_aggregator.save_to_database()

        db.session.commit()

    except ValueError as error:
        db.session.rollback()

        return jsonify({
            "error": str(error)
        }), 400

    except Exception:
        db.session.rollback()

        return jsonify({
            "error": "Failed to save or process reading"
        }), 500

    return jsonify(result), 201
