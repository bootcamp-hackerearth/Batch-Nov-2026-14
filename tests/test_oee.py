from datetime import datetime, timedelta, timezone

from machine_monitoring.oee import calculate_oee


def test_oee_calculation_t01():
    machine = {
        "machine_id": "M-001",
        "ideal_cycle_s": 60.0
    }

    readings = []

    start_time = datetime(2026, 12, 3, 6, 0, tzinfo=timezone.utc)

    for second in range(28800):

        if second < 24000:
            state = "RUN"
            total_count = int((second + 1) * 360 / 24000)
        elif second < 27000:
            state = "STOP"
            total_count = 360
        else:
            state = "PLANNED_STOP"
            total_count = 360

        good_count = int(total_count * 340 / 360)

        readings.append({
            "machine_id": "M-001",
            "ts": (start_time + timedelta(seconds=second)).isoformat(),
            "state": state,
            "total_count": total_count,
            "good_count": good_count
        })

    stop_events = [
        {
            "stop_id": 1,
            "machine_id": "M-001",
            "start_ts": (start_time + timedelta(seconds=24000)).isoformat(),
            "end_ts": (start_time + timedelta(seconds=27000)).isoformat(),
            "duration_s": 3000,
            "is_minor": False
        }
    ]

    result = calculate_oee(machine, readings, stop_events, [])

    assert result["planned_production_time_min"] == 450.0
    assert result["run_time_min"] == 400.0
    assert result["total_count"] == 360
    assert result["good_count"] == 340

    assert result["availability"] == 88.9
    assert result["performance"] == 90.0
    assert result["quality"] == 94.4
    assert result["oee"] == 75.6