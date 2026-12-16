
from datetime import datetime, timedelta

from app.services.counter_tracking import CounterTracker
from app.services.shift_aggregation import ShiftAggregator


def create_reading(count, seconds):
    return {
        "machine_id": "M001",
        "ts": (
            datetime(2026, 12, 13, 10, 0, 0)
            + timedelta(seconds=seconds)
        ).isoformat(),
        "state": "RUN",
        "total_count": count,
        "rejected_count": 0
    }


def test_counter_reset_integration():

    # Arrange
    counter_tracker = CounterTracker()
    shift_aggregator = ShiftAggregator()

    readings = [
        create_reading(89990, 0),
        create_reading(90000, 1),
        create_reading(12, 2),
        create_reading(15, 3)
    ]

    results = []

    # Act: Track counters and aggregate production
    for reading in readings:

        counter_result = counter_tracker.process_reading(reading)

        shift_aggregator.process_reading(
            reading,
            counter_result
        )

        results.append(counter_result)

    # Assert: Counter reset detected
    assert results[2]["production"] == 12
    assert results[2]["counter_reset"]["event"] == "counter_reset"

    # Production after reset
    assert results[3]["production"] == 3

    # Check cumulative production
    assert results[3]["total_production"] == 25

    # Check shift aggregation
    record = shift_aggregator.shift_data[
        ("M001", datetime(2026, 12, 13).date(), "A")
    ]

    assert record["total_count"] == 25
    assert record["good_count"] == 25
    assert record["rejected_count"] == 0
