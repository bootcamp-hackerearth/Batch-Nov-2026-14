from datetime import date, timedelta

from api.extensions import db
from api.models import StopEvent
from api.services.oee_calculation import get_shift_window
from api.services.stop_detection import process_stop_transition


def test_shift_boundary(client, create_machine, add_reading):
    """T-07: Split a stop between Shift A and Shift B."""

    create_machine()

    shift_a_start, shift_a_end = get_shift_window(
        date(2026, 12, 16),
        "A"
    )

    shift_b_start, shift_b_end = get_shift_window(
        date(2026, 12, 16),
        "B"
    )

    # Stop starts at 13:50 IST and ends at 14:10 IST.
    stop_start = shift_a_end - timedelta(minutes=10)
    stop_end = shift_b_start + timedelta(minutes=10)

    # Add readings for both shifts.
    add_reading(
        "M-001", shift_a_start, "RUN", 0, 0
    )

    add_reading(
        "M-001", stop_start, "STOP", 100, 95
    )

    add_reading(
        "M-001", stop_end, "RUN", 100, 95
    )

    add_reading(
        "M-001", shift_b_end - timedelta(seconds=1),
        "RUN", 200, 190
    )

    # Open the stop.
    process_stop_transition(
        "M-001",
        "RUN",
        "STOP",
        stop_start
    )

    # Close the stop after the shift boundary.
    process_stop_transition(
        "M-001",
        "STOP",
        "RUN",
        stop_end
    )

    db.session.commit()

    # Request OEE for both shifts.
    response = client.get(
        "/api/v1/oee?machine_id=M-001"
        "&from=2026-12-16&to=2026-12-16"
    )

    assert response.status_code == 200

    results = {
        result["shift"]: result
        for result in response.get_json()
    }

    # Verify that both shifts are calculated.
    assert "A" in results
    assert "B" in results

    # Each shift should receive exactly 10 minutes of downtime.
    assert results["A"]["run_min"] == 470.0
    assert results["B"]["run_min"] == 470.0

    # Verify the original stop event.
    saved_stop = StopEvent.query.one()

    assert saved_stop.duration_s == 1200
    assert saved_stop.is_minor is False