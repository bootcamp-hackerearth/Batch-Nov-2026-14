
from datetime import datetime, timedelta

from app.services.stop_detection import StopDetector
from app.services.planned_stop import PlannedStopDetector
from app.services.data_gap import DataGapDetector
from app.services.counter_tracking import CounterTracker
from app.services.shift_aggregation import ShiftAggregator


def create_reading(machine_id, timestamp, state, count):
    return {
        "machine_id": machine_id,
        "ts": timestamp.isoformat(),
        "state": state,
        "total_count": count,
        "rejected_count": 0
    }


def test_multi_machine_integration():

    # Arrange
    stop_detector = StopDetector()
    planned_stop_detector = PlannedStopDetector()
    data_gap_detector = DataGapDetector()
    counter_tracker = CounterTracker()
    shift_aggregator = ShiftAggregator()

    start_time = datetime(2026, 12, 13, 10, 0, 0)

    readings = [
        # Initial readings
        create_reading("M001", start_time, "RUN", 100),
        create_reading("M002", start_time, "RUN", 200),
        create_reading("M003", start_time, "RUN", 300),

        # M001 unexpected stop
        create_reading("M001", start_time + timedelta(seconds=1), "STOP", 100),

        # M002 planned stop
        create_reading("M002", start_time + timedelta(seconds=1), "PLANNED_STOP", 200),

        # All machines resume or continue
        create_reading("M001", start_time + timedelta(seconds=6), "RUN", 101),
        create_reading("M002", start_time + timedelta(seconds=6), "RUN", 201),
        create_reading("M003", start_time + timedelta(seconds=6), "RUN", 301)
    ]

    completed_stops = []
    completed_planned_stops = []

    # Act: Process readings using main.py's sequence
    for reading in readings:

        closed_gap = data_gap_detector.process_reading(reading)

        if closed_gap:
            stop_detector.reset_after_gap(reading)
            planned_stop_detector.reset_after_gap(reading)
            shift_aggregator.add_data_gap(closed_gap)

        else:
            completed_stop = stop_detector.process_reading(reading)

            if completed_stop:
                completed_stops.append(completed_stop)
                shift_aggregator.add_major_stop(completed_stop)

            completed_planned_stop = planned_stop_detector.process_reading(
                reading
            )

            if completed_planned_stop:
                completed_planned_stops.append(completed_planned_stop)
                shift_aggregator.add_planned_stop(completed_planned_stop)

        counter_result = counter_tracker.process_reading(reading)

        shift_aggregator.process_reading(
            reading,
            counter_result
        )

    # Assert: Unexpected stop for M001
    assert len(completed_stops) == 1
    assert completed_stops[0]["machine_id"] == "M001"
    assert completed_stops[0]["duration_s"] == 5
    assert completed_stops[0]["is_minor"] is True

    # Assert: Planned stop for M002
    assert len(completed_planned_stops) == 1
    assert completed_planned_stops[0]["machine_id"] == "M002"
    assert completed_planned_stops[0]["duration_s"] == 5

    # Assert: Each machine has independent production
    reports = {}

    for machine_id in ["M001", "M002", "M003"]:
        key = (machine_id, start_time.date(), "A")

        record = shift_aggregator.shift_data[key]

        assert record["total_count"] == 1
        assert record["good_count"] == 1

        reports[machine_id] = shift_aggregator.calculate_shift_oee(
            machine_id,
            start_time.date(),
            "A"
        )

    # Assert: Each machine gets its own OEE report
    assert len(reports) == 3

    assert reports["M001"]["machine_id"] == "M001"
    assert reports["M002"]["machine_id"] == "M002"
    assert reports["M003"]["machine_id"] == "M003"

    # Minor stop must not reduce availability
    assert reports["M001"]["planned_production_time"] == 480
    assert reports["M001"]["run_time"] == 480

    # Planned stop must reduce planned production time
    assert reports["M002"]["planned_production_time"] < 480

    # M003 has no stops
    assert reports["M003"]["planned_production_time"] == 480
    assert reports["M003"]["run_time"] == 480
