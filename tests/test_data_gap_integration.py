
from datetime import datetime, timedelta

from app.services.data_gap import DataGapDetector
from app.services.stop_detection import StopDetector
from app.services.planned_stop import PlannedStopDetector
from app.services.shift_aggregation import ShiftAggregator


def test_data_gap_integration():

    # Arrange
    data_gap_detector = DataGapDetector()
    stop_detector = StopDetector()
    planned_stop_detector = PlannedStopDetector()
    shift_aggregator = ShiftAggregator()

    start_time = datetime(2026, 12, 13, 10, 0, 0)

    initial_reading = {
        "machine_id": "M001",
        "ts": start_time.isoformat(),
        "state": "RUN",
        "total_count": 100,
        "rejected_count": 0
    }

    data_gap_detector.process_reading(initial_reading)
    stop_detector.process_reading(initial_reading)
    planned_stop_detector.process_reading(initial_reading)

    # Production before the gap
    shift_aggregator.process_reading(
        initial_reading,
        {
            "production": 100,
            "rejected_production": 0,
            "good_production": 100
        }
    )

    # Gap starts after 60 seconds
    gap_start_time = start_time + timedelta(seconds=60)
    gap_event = data_gap_detector.check_silence(
        "M001", gap_start_time
    )

    assert gap_event["status"] == "started"

    # Alert after 10 minutes of total silence
    alert_time = start_time + timedelta(minutes=10)
    alert = data_gap_detector.check_silence(
        "M001", alert_time
    )

    assert alert["status"] == "alert"

    # Recovery after 11 minutes
    recovery_time = start_time + timedelta(minutes=11)

    recovery_reading = {
        "machine_id": "M001",
        "ts": recovery_time.isoformat(),
        "state": "STOP",
        "total_count": 100,
        "rejected_count": 0
    }

    closed_gap = data_gap_detector.process_reading(
        recovery_reading
    )

    assert closed_gap["status"] == "closed"
    assert closed_gap["duration_s"] == 600

    stop_detector.reset_after_gap(recovery_reading)
    planned_stop_detector.reset_after_gap(recovery_reading)

    results = shift_aggregator.add_data_gap(closed_gap)

    assert len(results) == 1
    assert results[0]["duration_minutes"] == 10

    # Production resumes after the gap
    next_reading = {
        "machine_id": "M001",
        "ts": (
            recovery_time + timedelta(seconds=1)
        ).isoformat(),
        "state": "RUN",
        "total_count": 200,
        "rejected_count": 10
    }

    unexpected_stop = stop_detector.process_reading(
        next_reading
    )

    planned_stop = planned_stop_detector.process_reading(
        next_reading
    )

    assert unexpected_stop is None
    assert planned_stop is None

    # Add production after the gap
    shift_aggregator.process_reading(
        next_reading,
        {
            "production": 100,
            "rejected_production": 10,
            "good_production": 90
        }
    )

    # Act: Calculate OEE
    report = shift_aggregator.calculate_shift_oee(
        "M001",
        start_time.date(),
        "A"
    )

    # Assert: Data gap is excluded exactly once
    assert report["planned_production_time"] == 470
    assert report["run_time"] == 470

    record = shift_aggregator.shift_data[
        ("M001", start_time.date(), "A")
    ]

    assert record["total_count"] == 200
    assert record["good_count"] == 190
    assert record["gap_minutes"] == 10
    assert record["major_stop_minutes"] == 0
    assert record["planned_stop_minutes"] == 0
