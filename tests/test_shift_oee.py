from datetime import datetime, timedelta, timezone

from machine_monitoring.oee import calculate_shift_oee


def create_readings():
    readings = []

    start_time = datetime(
        2026, 12, 4, 13, 50, 0, tzinfo=timezone.utc
    )

    for second in range(1200):
        timestamp = start_time + timedelta(seconds=second)

        readings.append({
            "machine_id": "M-001",
            "ts": timestamp.isoformat(),
            "state": "RUN",
            "total_count": second // 60,
            "good_count": second // 60
        })

    return readings


def test_shift_oee_calculation():
    machine = {
        "machine_id": "M-001",
        "ideal_cycle_s": 60
    }

    start = datetime(
        2026, 12, 4, 13, 50, tzinfo=timezone.utc
    )
    end = datetime(
        2026, 12, 4, 14, 0, tzinfo=timezone.utc
    )

    result = calculate_shift_oee(
        machine,
        create_readings(),
        [],
        [],
        start,
        end
    )

    assert result["observation_time_min"] == 10
    assert result["planned_production_time_min"] == 10
    assert result["run_time_min"] == 10
    assert result["machine_id"] == "M-001"


def test_stop_crossing_shift_boundary():
    machine = {
        "machine_id": "M-001",
        "ideal_cycle_s": 60
    }

    readings = create_readings()

    stop_events = [
        {
            "machine_id": "M-001",
            "start_ts": "2026-12-04T13:55:00+00:00",
            "end_ts": "2026-12-04T14:05:00+00:00",
            "duration_s": 600,
            "is_minor": False
        }
    ]

    shift_a_start = datetime(
        2026, 12, 4, 13, 50, tzinfo=timezone.utc
    )
    shift_a_end = datetime(
        2026, 12, 4, 14, 0, tzinfo=timezone.utc
    )

    shift_b_start = shift_a_end
    shift_b_end = datetime(
        2026, 12, 4, 14, 10, tzinfo=timezone.utc
    )

    result_a = calculate_shift_oee(
        machine,
        readings,
        stop_events,
        [],
        shift_a_start,
        shift_a_end
    )

    result_b = calculate_shift_oee(
        machine,
        readings,
        stop_events,
        [],
        shift_b_start,
        shift_b_end
    )

    assert result_a["major_stop_time_min"] == 5
    assert result_b["major_stop_time_min"] == 5

    assert result_a["run_time_min"] == 5
    assert result_b["run_time_min"] == 5