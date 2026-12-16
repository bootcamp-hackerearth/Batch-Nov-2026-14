from datetime import date, timedelta

from api.extensions import db
from api.models import DataGap, StopEvent
from api.services.data_gap_detection import detect_data_gap
from api.services.oee_calculation import get_shift_window


def test_data_gap_excluded(client, create_machine, add_reading):
    """T-03: A 10-minute data gap is recorded and excluded from OEE."""

    create_machine()

    shift_start, shift_end = get_shift_window(
        date(2026, 12, 16),
        "A"
    )

    baseline_ts = shift_start - timedelta(seconds=1)
    first_ts = shift_start

    previous_ts = shift_start + timedelta(hours=1)
    current_ts = previous_ts + timedelta(seconds=601)

    final_ts = shift_end - timedelta(seconds=1)

    add_reading("M-001", baseline_ts, "RUN", 0, 0)
    add_reading("M-001", first_ts, "RUN", 0, 0)

    add_reading("M-001", previous_ts, "RUN", 50, 47)
    add_reading("M-001", current_ts, "RUN", 55, 52)

    add_reading("M-001", final_ts, "RUN", 100, 95)

    # Detect the missing-data interval.
    gap = detect_data_gap(
        machine_id="M-001",
        previous_ts=previous_ts,
        current_ts=current_ts
    )

    assert gap is not None

    db.session.commit()

    # Verify that the gap was saved.
    saved_gap = DataGap.query.one()

    gap_duration = (
        saved_gap.end_ts - saved_gap.start_ts
    ).total_seconds()

    assert gap_duration == 600

    # A data gap must not create a machine stop.
    assert StopEvent.query.count() == 0

    response = client.get(
        "/api/v1/oee?machine_id=M-001"
        "&from=2026-12-16&to=2026-12-16"
    )

    assert response.status_code == 200

    result = response.get_json()[0]

    # 480 - 10 minutes of missing data.
    assert result["planned_min"] == 470.0
    assert result["run_min"] == 470.0