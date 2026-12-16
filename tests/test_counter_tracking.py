
from datetime import datetime, timedelta

from app.services.counter_tracking import CounterTracker


def create_reading(count, seconds, rejected_count=0):
    return {
        "machine_id": "M001",
        "ts": (
            datetime(2026, 12, 11, 10, 0, 0)
            + timedelta(seconds=seconds)
        ).isoformat(),
        "total_count": count,
        "rejected_count": rejected_count
    }


def test_normal_counter_increase():

    tracker = CounterTracker()

    tracker.process_reading(create_reading(100, 0))
    result = tracker.process_reading(create_reading(105, 1))

    assert result["production"] == 5
    assert result["total_production"] == 5
    assert result["rejected_production"] == 0
    assert result["good_count"] == 5
    assert result["counter_reset"] is None


def test_rejected_production():

    tracker = CounterTracker()

    tracker.process_reading(create_reading(100, 0, 0))
    result = tracker.process_reading(create_reading(110, 1, 1))

    assert result["production"] == 10
    assert result["rejected_production"] == 1
    assert result["good_production"] == 9
    assert result["total_rejected"] == 1
    assert result["good_count"] == 9


def test_counter_reset():

    tracker = CounterTracker()

    tracker.process_reading(create_reading(100, 0))
    tracker.process_reading(create_reading(103, 1))

    result = tracker.process_reading(create_reading(0, 2))

    assert result["production"] == 0
    assert result["counter_reset"]["event"] == "counter_reset"


def test_production_after_counter_reset():

    tracker = CounterTracker()

    tracker.process_reading(create_reading(100, 0))
    tracker.process_reading(create_reading(103, 1))
    tracker.process_reading(create_reading(0, 2))

    result = tracker.process_reading(create_reading(5, 3))

    assert result["production"] == 5
    assert result["total_production"] == 8
    assert result["good_count"] == 8

def test_t05_counter_reset_from_90000_to_12():

    tracker = CounterTracker()

    # Arrange
    tracker.process_reading(create_reading(89990, 0))

    # Act
    tracker.process_reading(create_reading(90000, 1))
    result = tracker.process_reading(create_reading(12, 2))

    # Assert
    assert result["production"] == 12
    assert result["counter_reset"]["event"] == "counter_reset"
    assert result["total_production"] == 22
