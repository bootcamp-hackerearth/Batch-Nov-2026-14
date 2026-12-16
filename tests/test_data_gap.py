
from datetime import datetime, timedelta

from app.services.data_gap import DataGapDetector


def create_reading(machine_id, timestamp):
    return {
        "machine_id": machine_id,
        "ts": timestamp.isoformat()
    }


def test_normal_readings_do_not_create_gap():

    detector = DataGapDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(create_reading("M001", now))

    result = detector.check_silence(
        "M001",
        now + timedelta(seconds=30)
    )

    assert result is None
    assert "M001" not in detector.open_gaps


def test_data_gap_starts_after_60_seconds():

    detector = DataGapDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(create_reading("M001", now))

    result = detector.check_silence(
        "M001",
        now + timedelta(seconds=60)
    )

    assert result["status"] == "started"
    assert "M001" in detector.open_gaps


def test_data_gap_closes_when_reading_resumes():

    detector = DataGapDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(create_reading("M001", now))

    detector.check_silence(
        "M001",
        now + timedelta(seconds=60)
    )

    result = detector.process_reading(
        create_reading("M001", now + timedelta(seconds=120))
    )

    assert result["status"] == "closed"
    assert result["duration_s"] == 60
    assert "M001" not in detector.open_gaps



def test_alert_at_exactly_10_minutes():

    detector = DataGapDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(create_reading("M001", now))

    detector.check_silence(
        "M001",
        now + timedelta(seconds=60)
    )

    result = detector.check_silence(
        "M001",
        now + timedelta(seconds=600)
    )

    assert result is not None
    assert result["status"] == "alert"


def test_alert_after_10_minutes_of_data_gap():

    detector = DataGapDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(create_reading("M001", now))

    detector.check_silence(
        "M001",
        now + timedelta(seconds=60)
    )

    result = detector.check_silence(
        "M001",
        now + timedelta(seconds=661)
    )

    assert result["status"] == "alert"


def test_alert_is_not_repeated():

    detector = DataGapDetector()
    now = datetime(2026, 12, 11, 10, 0, 0)

    detector.process_reading(create_reading("M001", now))

    detector.check_silence(
        "M001",
        now + timedelta(seconds=60)
    )

    detector.check_silence(
        "M001",
        now + timedelta(seconds=661)
    )

    result = detector.check_silence(
        "M001",
        now + timedelta(seconds=700)
    )

    assert result is None
