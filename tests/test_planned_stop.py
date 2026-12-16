
from datetime import datetime, timedelta

from app.services.planned_stop import PlannedStopDetector


def create_reading(machine_id, state, timestamp):
    return {
        "machine_id": machine_id,
        "state": state,
        "ts": timestamp.isoformat()
    }


def test_planned_stop_starts():

    detector = PlannedStopDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(
        create_reading("M002", "PLANNED_STOP", now)
    )

    assert "M002" in detector.open_stops


def test_planned_stop_duration():

    detector = PlannedStopDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(
        create_reading("M002", "PLANNED_STOP", now)
    )

    result = detector.process_reading(
        create_reading(
            "M002",
            "RUN",
            now + timedelta(seconds=5)
        )
    )

    assert result["duration_s"] == 5
    assert "M002" not in detector.open_stops


def test_repeated_planned_stop_does_not_reset_start():

    detector = PlannedStopDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(
        create_reading("M002", "PLANNED_STOP", now)
    )

    detector.process_reading(
        create_reading(
            "M002",
            "PLANNED_STOP",
            now + timedelta(seconds=2)
        )
    )

    assert detector.open_stops["M002"] == now


def test_gap_recovery_does_not_use_old_planned_stop_time():

    detector = PlannedStopDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(
        create_reading("M002", "PLANNED_STOP", now)
    )

    # Recover after a five-minute gap
    recovered_reading = create_reading(
        "M002",
        "PLANNED_STOP",
        now + timedelta(minutes=5)
    )

    detector.reset_after_gap(recovered_reading)

    # Start time must be recovery time, not the old time
    assert detector.open_stops["M002"] == now + timedelta(minutes=5)


def test_planned_stop_detected_normally_after_gap():

    detector = PlannedStopDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    recovered_reading = create_reading(
        "M002",
        "PLANNED_STOP",
        now + timedelta(minutes=5)
    )

    detector.reset_after_gap(recovered_reading)

    result = detector.process_reading(
        create_reading(
            "M002",
            "RUN",
            now + timedelta(minutes=5, seconds=10)
        )
    )

    assert result["duration_s"] == 10
    assert "M002" not in detector.open_stops
