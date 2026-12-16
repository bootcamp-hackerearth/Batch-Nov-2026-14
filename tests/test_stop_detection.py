
from datetime import datetime, timedelta

import pytest

from app.services.stop_detection import StopDetector


def create_reading(machine_id, state, timestamp):
    return {
        "machine_id": machine_id,
        "state": state,
        "ts": timestamp.isoformat()
    }


def test_stop_event_starts():
    detector = StopDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(
        create_reading("M001", "RUN", now)
    )

    detector.process_reading(
        create_reading("M001", "STOP", now + timedelta(seconds=1))
    )

    assert "M001" in detector.open_stops


def test_repeated_stop_does_not_create_duplicate():
    detector = StopDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(
        create_reading("M001", "RUN", now)
    )

    detector.process_reading(
        create_reading("M001", "STOP", now + timedelta(seconds=1))
    )

    original_stop_id = detector.open_stops["M001"]["stop_id"]

    detector.process_reading(
        create_reading("M001", "STOP", now + timedelta(seconds=2))
    )

    assert detector.open_stops["M001"]["stop_id"] == original_stop_id


def test_stop_event_closes_and_calculates_duration():
    detector = StopDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(
        create_reading("M001", "RUN", now)
    )

    detector.process_reading(
        create_reading("M001", "STOP", now + timedelta(seconds=1))
    )

    result = detector.process_reading(
        create_reading("M001", "RUN", now + timedelta(seconds=6))
    )

    assert result["duration_s"] == 5
    assert result["is_minor"] is True
    assert "M001" not in detector.open_stops


@pytest.mark.parametrize(
    "duration, expected",
    [
        (299, True),
        (300, False),
        (301, False)
    ]
)
def test_minor_stop_threshold(duration, expected):
    detector = StopDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(
        create_reading("M001", "RUN", now)
    )

    detector.process_reading(
        create_reading("M001", "STOP", now + timedelta(seconds=1))
    )

    result = detector.process_reading(
        create_reading(
            "M001",
            "RUN",
            now + timedelta(seconds=1 + duration)
        )
    )

    assert result["duration_s"] == duration
    assert result["is_minor"] is expected

def test_gap_recovery_does_not_create_false_stop():
    detector = StopDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    # Machine was RUN before the gap
    detector.process_reading(
        create_reading("M001", "RUN", now)
    )

    # Connection recovers and first reading is STOP
    recovered_reading = create_reading(
        "M001",
        "STOP",
        now + timedelta(minutes=5)
    )

    detector.reset_after_gap(recovered_reading)

    # No stop should be created across the gap
    assert "M001" not in detector.open_stops
    assert detector.previous_states["M001"] == "STOP"


def test_normal_stop_detected_after_gap_recovery():
    detector = StopDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(
        create_reading("M001", "RUN", now)
    )

    # Recover after a gap
    recovered_reading = create_reading(
        "M001",
        "RUN",
        now + timedelta(minutes=5)
    )

    detector.reset_after_gap(recovered_reading)

    # A genuine RUN -> STOP transition after recovery
    detector.process_reading(
        create_reading(
            "M001",
            "STOP",
            now + timedelta(minutes=5, seconds=1)
        )
    )

    assert "M001" in detector.open_stops
