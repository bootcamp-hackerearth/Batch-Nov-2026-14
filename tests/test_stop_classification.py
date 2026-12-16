import pytest

from datetime import datetime, timedelta
from app.services.stop_classification import get_unclassified_stops
from app.services.stop_classification import classify_stop


def create_stop(duration=300):

    end_time = datetime(2026, 12, 11, 10, 0, 0)

    return {
        "stop_id": "STOP001",
        "machine_id": "M001",
        "start_ts": end_time - timedelta(seconds=duration),
        "end_ts": end_time,
        "duration_s": duration,
        "is_minor": duration < 300,
        "category": None,
        "reason_code": None,
        "classified_by": None
    }


def test_classify_major_stop():

    # Arrange
    stop = create_stop(300)

    # Act
    result = classify_stop(
        stop,
        "equipment",
        "motor_failure",
        "OP001",
        stop["end_ts"] + timedelta(minutes=5)
    )

    # Assert
    assert result["category"] == "equipment"
    assert result["reason_code"] == "motor_failure"
    assert result["classified_by"] == "OP001"


def test_minor_stop_cannot_be_classified():

    stop = create_stop(299)

    with pytest.raises(ValueError):
        classify_stop(
            stop,
            "equipment",
            "motor_failure",
            "OP001",
            stop["end_ts"]
        )


def test_invalid_category():

    stop = create_stop(300)

    with pytest.raises(ValueError):
        classify_stop(
            stop,
            "electricity",
            "power_failure",
            "OP001",
            stop["end_ts"]
        )


def test_classification_after_15_minutes():

    stop = create_stop(300)

    with pytest.raises(ValueError):
        classify_stop(
            stop,
            "equipment",
            "motor_failure",
            "OP001",
            stop["end_ts"] + timedelta(minutes=16)
        )


def test_reason_code_is_required():

    stop = create_stop(300)

    with pytest.raises(ValueError):
        classify_stop(
            stop,
            "equipment",
            "",
            "OP001",
            stop["end_ts"]
        )



def test_unclassified_stop_appears_after_15_minutes():

    stop = create_stop(360)

    current_time = stop["end_ts"] + timedelta(minutes=16)

    result = get_unclassified_stops([stop], current_time)

    assert len(result) == 1
    assert result[0]["stop_id"] == "STOP001"


def test_unclassified_stop_does_not_appear_before_deadline():

    stop = create_stop(360)

    current_time = stop["end_ts"] + timedelta(minutes=10)

    result = get_unclassified_stops([stop], current_time)

    assert result == []


def test_classified_stop_does_not_appear():

    stop = create_stop(360)

    classify_stop(
        stop,
        "equipment",
        "motor_failure",
        "OP001",
        stop["end_ts"] + timedelta(minutes=5)
    )

    current_time = stop["end_ts"] + timedelta(minutes=20)

    result = get_unclassified_stops([stop], current_time)

    assert result == []
