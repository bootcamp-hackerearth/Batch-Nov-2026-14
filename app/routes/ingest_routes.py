
from flask import Blueprint, request, jsonify
from datetime import datetime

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

# Store completed stop events for classification
completed_stop_events = {}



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

    # Validate machine ID
    machine_id = reading["machine_id"]

    if not isinstance(machine_id, str) or not machine_id.strip():
        return "Invalid machine_id"

    if machine_id not in MACHINE_CONFIG:
        return "Machine not found"

    # Validate machine state
    state = reading["state"]

    if not isinstance(state, str):
        return "Invalid machine state"

    if state not in ["RUN", "STOP", "PLANNED_STOP"]:
        return "Invalid machine state"

    # Validate total count
    total_count = reading["total_count"]

    if (
        not isinstance(total_count, int)
        or isinstance(total_count, bool)
        or total_count < 0
    ):
        return "Invalid total_count"

    # Validate rejected count
    rejected_count = reading["rejected_count"]

    if (
        not isinstance(rejected_count, int)
        or isinstance(rejected_count, bool)
        or rejected_count < 0
    ):
        return "Invalid rejected_count"

    if rejected_count > total_count:
        return "Rejected count cannot exceed total count"

    # Validate timestamp
    timestamp = reading["ts"]

    if not isinstance(timestamp, str) or not timestamp.strip():
        return "Invalid timestamp"

    try:
        datetime.fromisoformat(timestamp)
    except ValueError:
        return "Invalid timestamp"

    return None


def process_reading(reading):

    # 1. Data gap detection and recovery
    closed_gap = data_gap_detector.process_reading(reading)

    major_stop = None
    planned_stop = None

    if closed_gap:

        # Reset stop detectors after data gap
        stop_detector.reset_after_gap(reading)
        planned_stop_detector.reset_after_gap(reading)

        # Reset counter baselines after data gap
        counter_tracker.reset_after_gap(reading)

        shift_aggregator.add_data_gap(closed_gap)

    else:

        # 2. Unexpected stop detection
        completed_stop = stop_detector.process_reading(reading)

        if completed_stop:
            shift_aggregator.add_major_stop(completed_stop)

            completed_stop_events[completed_stop["stop_id"]] = (
                completed_stop
            )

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
    shift_response["shift_date"] = shift_result["shift_date"].strftime(
        "%Y-%m-%d"
    )

    if counter_result["counter_reset"]:
        counter_result["counter_reset"]["ts"] = (
            counter_result["counter_reset"]["ts"].isoformat()
        )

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

    data = request.get_json(silent=True)

    # Handle batch readings
    if isinstance(data, list):

        if not data:
            return jsonify({"error": "Reading list cannot be empty"}), 400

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
                process_reading(reading)
                accepted += 1

            except ValueError as error:
                rejected.append({
                    "index": index,
                    "error": str(error)
                })

        return jsonify({
            "accepted": accepted,
            "rejected": len(rejected),
            "rejected_readings": rejected
        }), 202

    # Handle one reading (backward compatibility)
    error = validate_reading(data)

    if error:
        status_code = 404 if error == "Machine not found" else 400
        return jsonify({"error": error}), status_code

    try:
        result = process_reading(data)
    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    return jsonify(result), 201
