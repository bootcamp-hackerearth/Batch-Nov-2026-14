
from datetime import datetime, timedelta

from app.services.stop_detection import StopDetector
from app.services.stop_classification import (
    classify_stop,
    get_unclassified_stops
)


def test_major_stop_integration():

    # Arrange
    detector = StopDetector()

    start_time = datetime(2026, 12, 13, 10, 0, 0)

    run_reading = {
        "machine_id": "M001",
        "ts": start_time.isoformat(),
        "state": "RUN"
    }

    stop_reading = {
        "machine_id": "M001",
        "ts": (start_time + timedelta(seconds=10)).isoformat(),
        "state": "STOP"
    }

    resume_reading = {
        "machine_id": "M001",
        "ts": (start_time + timedelta(seconds=400)).isoformat(),
        "state": "RUN"
    }

    detector.process_reading(run_reading)
    detector.process_reading(stop_reading)

    # Act: Complete a 390-second stop
    stop_event = detector.process_reading(resume_reading)

    # Assert: Stop is major
    assert stop_event is not None
    assert stop_event["duration_s"] == 390
    assert stop_event["is_minor"] is False

    stop_events = [stop_event]

    # Before the 15-minute deadline
    before_deadline = stop_event["end_ts"] + timedelta(minutes=14)

    unclassified = get_unclassified_stops(
        stop_events,
        before_deadline
    )

    assert len(unclassified) == 0

    # After the 15-minute deadline
    after_deadline = stop_event["end_ts"] + timedelta(minutes=16)

    unclassified = get_unclassified_stops(
        stop_events,
        after_deadline
    )

    assert len(unclassified) == 1

    # Classify the major stop
    classify_stop(
        stop_event=stop_event,
        category="equipment",
        reason_code="MOTOR_FAILURE",
        operator_id="OP001",
        classified_at=after_deadline - timedelta(minutes=1)
    )

    # Classified stop should disappear from unclassified list
    unclassified = get_unclassified_stops(
        stop_events,
        after_deadline
    )

    assert len(unclassified) == 0
    assert stop_event["category"] == "equipment"
    assert stop_event["reason_code"] == "MOTOR_FAILURE"
