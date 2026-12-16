from datetime import date, timedelta

from api.extensions import db
from api.models import StopEvent
from api.services.oee_calculation import get_shift_window


def test_oee_example(client, create_machine, add_reading):
    """T-01: Verify the OEE example from the BRD."""

    create_machine()

    shift_start, shift_end = get_shift_window(
        date(2026, 12, 16),
        "A"
    )

    # Initial counter reading before the shift.
    add_reading(
        "M-001",
        shift_start - timedelta(seconds=1),
        "RUN",
        0,
        0
    )

    # Planned stop: 30 minutes.
    planned_stop_readings = []

    for second in range(30 * 60):

        from api.models import MachineStateTS

        planned_stop_readings.append(
            MachineStateTS(
                machine_id="M-001",
                ts=shift_start + timedelta(seconds=second),
                state="PLANNED_STOP",
                total_count=0,
                good_count=0
            )
        )

    db.session.add_all(planned_stop_readings)

    # Production count at the end of the shift.
    add_reading(
        "M-001",
        shift_end - timedelta(seconds=1),
        "RUN",
        360,
        340
    )

    # Major unplanned stop: 50 minutes.
    db.session.add(
        StopEvent(
            machine_id="M-001",
            start_ts=shift_start + timedelta(minutes=30),
            end_ts=shift_start + timedelta(minutes=80),
            duration_s=3000,
            is_minor=False
        )
    )

    db.session.commit()

    response = client.get(
        "/api/v1/oee?machine_id=M-001"
        "&from=2026-12-16&to=2026-12-16"
    )

    assert response.status_code == 200

    results = response.get_json()

    assert len(results) == 1

    result = results[0]

    assert result["shift"] == "A"
    assert result["planned_min"] == 450.0
    assert result["run_min"] == 400.0

    assert result["total_count"] == 360
    assert result["good_count"] == 340

    assert result["availability"] == 88.9
    assert result["performance"] == 90.0
    assert result["quality"] == 94.4
    assert result["oee"] == 75.6