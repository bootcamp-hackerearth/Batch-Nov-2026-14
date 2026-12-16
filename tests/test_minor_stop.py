from datetime import date, timedelta

from api.extensions import db
from api.models import StopEvent
from api.services.oee_calculation import get_shift_window
from api.services.stop_detection import process_stop_transition


def test_minor_stop(client, create_machine, add_reading):
    """T-02: A 120-second minor stop must not reduce availability."""

    create_machine()

    shift_start, shift_end = get_shift_window(
        date(2026, 12, 16),
        "A"
    )

    add_reading(
        "M-001",
        shift_start - timedelta(seconds=1),
        "RUN",
        0,
        0
    )

    add_reading(
        "M-001",
        shift_start,
        "RUN",
        0,
        0
    )

    add_reading(
        "M-001",
        shift_end - timedelta(seconds=1),
        "RUN",
        478,
        454
    )

    # Simulate a machine stopping.
    stop_start = shift_start + timedelta(hours=2)
    stop_end = stop_start + timedelta(seconds=120)

    process_stop_transition(
        "M-001",
        "RUN",
        "STOP",
        stop_start
    )

    # Machine resumes after 120 seconds.
    process_stop_transition(
        "M-001",
        "STOP",
        "RUN",
        stop_end
    )

    db.session.commit()

    response = client.get(
        "/api/v1/oee?machine_id=M-001"
        "&from=2026-12-16&to=2026-12-16"
    )

    assert response.status_code == 200

    result = response.get_json()[0]

    # Minor stop must not reduce availability.
    assert result["planned_min"] == 480.0
    assert result["run_min"] == 480.0
    assert result["availability"] == 100.0

    # Production performance is below ideal.
    assert result["performance"] < 100.0

    # Verify the stop was automatically marked as minor.
    saved_stop = StopEvent.query.one()

    assert saved_stop.duration_s == 120
    assert saved_stop.is_minor is True
    assert saved_stop.category is None
    assert saved_stop.reason_code is None