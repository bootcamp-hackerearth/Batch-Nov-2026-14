from machine_monitoring.counters import calculate_production_counts


def test_detect_counter_reset():
    readings = [
        {
            "machine_id": "M-001",
            "ts": "2026-12-04T00:00:00+00:00",
            "total_count": 90000,
            "good_count": 89900
        },
        {
            "machine_id": "M-001",
            "ts": "2026-12-04T00:00:01+00:00",
            "total_count": 12,
            "good_count": 10
        }
    ]

    total, good, events = calculate_production_counts(
        readings, "M-001"
    )

    assert total == 12
    assert good == 10
    assert len(events) == 1
    assert events[0].previous_count == 90000
    assert events[0].new_count == 12
    assert events[0].increment == 12


def test_calculate_normal_counter_increments():
    readings = [
        {
            "machine_id": "M-001",
            "ts": "2026-12-04T00:00:00+00:00",
            "total_count": 100,
            "good_count": 95
        },
        {
            "machine_id": "M-001",
            "ts": "2026-12-04T00:00:01+00:00",
            "total_count": 105,
            "good_count": 99
        }
    ]

    total, good, events = calculate_production_counts(
        readings, "M-001"
    )

    assert total == 5
    assert good == 4
    assert len(events) == 0