from datetime import datetime, timedelta, timezone

from api.extensions import db
from api.models import StopEvent


def test_classification_deadline(client, create_machine):
    """T-04: An unclassified major stop appears after 15 minutes."""

    create_machine()

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    # Major stop ended 16 minutes ago.
    overdue_stop = StopEvent(
        machine_id="M-001",
        start_ts=now - timedelta(minutes=22),
        end_ts=now - timedelta(minutes=16),
        duration_s=360,
        is_minor=False,
        category=None
    )

    # Major stop ended only 14 minutes ago.
    recent_stop = StopEvent(
        machine_id="M-001",
        start_ts=now - timedelta(minutes=20),
        end_ts=now - timedelta(minutes=14),
        duration_s=360,
        is_minor=False,
        category=None
    )

    # Minor stops do not require classification.
    minor_stop = StopEvent(
        machine_id="M-001",
        start_ts=now - timedelta(minutes=22),
        end_ts=now - timedelta(minutes=20),
        duration_s=120,
        is_minor=True,
        category=None
    )

    db.session.add_all([
        overdue_stop,
        recent_stop,
        minor_stop
    ])

    db.session.commit()

    response = client.get(
        "/api/v1/stops?machine_id=M-001&unclassified=true"
    )

    assert response.status_code == 200

    results = response.get_json()

    assert len(results) == 1

    assert results[0]["stop_id"] == overdue_stop.stop_id
    assert results[0]["is_minor"] is False
    assert results[0]["category"] is None