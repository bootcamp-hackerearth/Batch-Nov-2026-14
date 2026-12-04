from machine_monitoring.gaps import detect_data_gaps


def test_detect_data_gap():
    readings = [
        {
            "machine_id": "M-001",
            "ts": "2026-12-04T00:00:00+00:00",
            "state": "RUN",
            "total_count": 10,
            "good_count": 9
        },
        {
            "machine_id": "M-001",
            "ts": "2026-12-04T00:10:01+00:00",
            "state": "RUN",
            "total_count": 10,
            "good_count": 9
        }
    ]

    gaps = detect_data_gaps(readings)

    assert len(gaps) == 1
    assert gaps[0].machine_id == "M-001"
    assert gaps[0].duration_s == 600
    assert gaps[0].alert is True


def test_no_gap_between_consecutive_readings():
    readings = [
        {
            "machine_id": "M-001",
            "ts": "2026-12-04T00:00:00+00:00",
            "state": "RUN",
            "total_count": 10,
            "good_count": 9
        },
        {
            "machine_id": "M-001",
            "ts": "2026-12-04T00:00:01+00:00",
            "state": "RUN",
            "total_count": 10,
            "good_count": 9
        }
    ]

    gaps = detect_data_gaps(readings)

    assert len(gaps) == 0