from api.extensions import db
from api.models import MachineStateTS, CounterEvent
from api.services.oee_calculation import calculate_production_counts


def test_counter_reset(client, create_machine):
    """T-05: Counter reset from 90000 to 12."""

    create_machine()

    payload = [
        {
            "machine_id": "M-001",
            "ts": "2026-12-16T00:00:00Z",
            "state": "RUN",
            "total_count": 90000,
            "good_count": 89990
        },
        {
            "machine_id": "M-001",
            "ts": "2026-12-16T00:00:01Z",
            "state": "RUN",
            "total_count": 12,
            "good_count": 11
        }
    ]

    # Send readings through the ingestion API.
    response = client.post(
        "/api/v1/ingest/states",
        json=payload
    )

    assert response.status_code == 202
    assert response.get_json()["accepted"] == 2

    # Retrieve saved readings.
    readings = MachineStateTS.query.filter_by(
        machine_id="M-001"
    ).order_by(
        MachineStateTS.ts.asc()
    ).all()

    assert len(readings) == 2

    # Verify reset-aware production calculation.
    total_count, good_count = calculate_production_counts(
        readings
    )

    assert total_count == 12
    assert good_count == 11

    # Verify counter reset event.
    events = CounterEvent.query.filter_by(
        machine_id="M-001"
    ).all()

    assert len(events) == 1
    assert events[0].event == "counter_reset"
    assert events[0].ts == readings[1].ts