from datetime import datetime, timedelta, timezone

from api.extensions import db


def test_silent_controller_alert(client, create_machine, add_reading):
    """T-06: Raise a data_gap alert when a machine is silent for 10 minutes."""

    create_machine()

    # Simulate the last reading arriving 11 minutes ago.
    last_reading_time = (
        datetime.now(timezone.utc).replace(tzinfo=None)
        - timedelta(minutes=11)
    )

    add_reading(
        machine_id="M-001",
        timestamp=last_reading_time,
        state="RUN",
        total_count=100,
        good_count=95
    )

    db.session.commit()

    # Request machine alerts.
    response = client.get("/api/v1/alerts")

    assert response.status_code == 200

    alerts = response.get_json()

    # Find the silent controller alert.
    silence_alert = next(
        (
            alert for alert in alerts
            if alert["machine_id"] == "M-001"
            and alert["source"] == "silence"
        ),
        None
    )

    assert silence_alert is not None
    assert silence_alert["type"] == "data_gap"
    assert silence_alert["status"] == "unknown"
    assert silence_alert["duration_minutes"] >= 10