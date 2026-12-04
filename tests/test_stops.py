from datetime import datetime, timedelta, timezone

from machine_monitoring.stops import detect_stops


def create_reading(machine_id, timestamp, state):
    return {
        "machine_id": machine_id,
        "ts": timestamp.isoformat(),
        "state": state,
        "total_count": 0
    }


def test_detect_minor_stop():
    start = datetime(2026, 12, 3, 10, 0, tzinfo=timezone.utc)

    readings = [
        create_reading("M-001", start, "RUN"),
        create_reading("M-001", start + timedelta(seconds=1), "STOP"),
        create_reading("M-001", start + timedelta(seconds=121), "RUN")
    ]

    stops = detect_stops(readings)

    assert len(stops) == 1
    assert stops[0].duration_s == 120
    assert stops[0].is_minor is True


def test_detect_major_stop():
    start = datetime(2026, 12, 3, 10, 0, tzinfo=timezone.utc)

    readings = [
        create_reading("M-001", start, "RUN"),
        create_reading("M-001", start + timedelta(seconds=1), "STOP"),
        create_reading("M-001", start + timedelta(seconds=301), "RUN")
    ]

    stops = detect_stops(readings)

    assert len(stops) == 1
    assert stops[0].duration_s == 300
    assert stops[0].is_minor is False


def test_ignore_planned_stop():
    start = datetime(2026, 12, 3, 10, 0, tzinfo=timezone.utc)

    readings = [
        create_reading("M-001", start, "RUN"),
        create_reading("M-001", start + timedelta(seconds=1), "PLANNED_STOP"),
        create_reading("M-001", start + timedelta(seconds=301), "RUN")
    ]

    stops = detect_stops(readings)

    assert len(stops) == 0

def test_ignore_incomplete_stop():
    start = datetime(2026, 12, 3, 10, 0, tzinfo=timezone.utc)

    readings = [
        create_reading("M-001", start, "RUN"),
        create_reading("M-001", start + timedelta(seconds=1), "STOP"),
        create_reading("M-001", start + timedelta(seconds=2), "STOP")
    ]

    stops = detect_stops(readings)

    assert len(stops) == 0