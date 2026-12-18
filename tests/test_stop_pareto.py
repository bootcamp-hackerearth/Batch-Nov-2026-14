from datetime import datetime, timedelta, timezone

from api.extensions import db
from api.models import StopEvent


def test_stop_pareto(client, create_machine):
    """Verify downtime aggregation by category."""

    create_machine()

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    # Add a classified equipment stop of 10 minutes.
    equipment_start = now - timedelta(hours=2)

    db.session.add(
        StopEvent(
            machine_id="M-001",
            start_ts=equipment_start,
            end_ts=equipment_start + timedelta(minutes=10),
            duration_s=600,
            is_minor=False,
            category="equipment",
            reason_code="bearing_failure",
            classified_by="OP-001"
        )
    )

    # Add an unclassified stop of 5 minutes.
    unclassified_start = now - timedelta(hours=1)

    db.session.add(
        StopEvent(
            machine_id="M-001",
            start_ts=unclassified_start,
            end_ts=unclassified_start + timedelta(minutes=5),
            duration_s=300,
            is_minor=False
        )
    )

    db.session.commit()

    response = client.get(
        "/api/v1/dashboard/pareto?machine_id=M-001&days=7"
    )

    assert response.status_code == 200

    results = {
        item["category"]: item
        for item in response.get_json()
    }

    assert results["equipment"]["minutes"] == 10.0
    assert results["unclassified"]["minutes"] == 5.0

    assert results["equipment"]["share"] == 66.7
    assert results["unclassified"]["share"] == 33.3