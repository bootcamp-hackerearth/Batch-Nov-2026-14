
import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


BASE_READING = {
    "machine_id": "M001",
    "ts": "2026-12-16T10:00:00",
    "state": "RUN",
    "total_count": 100,
    "rejected_count": 5
}


@pytest.mark.parametrize(
    "field,value,expected_status,expected_error",
    [
        ("machine_id", [], 400, "Invalid machine_id"),
        ("machine_id", "M999", 404, "Machine not found"),
        ("state", "IDLE", 400, "Invalid machine state"),
        ("total_count", -5, 400, "Invalid total_count"),
        ("total_count", True, 400, "Invalid total_count"),
        ("ts", "hello", 400, "Invalid timestamp"),
    ]
)
def test_invalid_readings(
    client,
    field,
    value,
    expected_status,
    expected_error
):
    reading = BASE_READING.copy()
    reading[field] = value

    response = client.post(
        "/api/v1/ingest/states",
        json=reading
    )

    assert response.status_code == expected_status
    assert response.get_json()["error"] == expected_error


def test_batch_invalid_readings(client):
    invalid_reading = BASE_READING.copy()
    invalid_reading["machine_id"] = []

    response = client.post(
        "/api/v1/ingest/states",
        json=[invalid_reading]
    )

    assert response.status_code == 202

    result = response.get_json()

    assert result["accepted"] == 0
    assert result["rejected"] == 1
    assert result["rejected_readings"][0]["index"] == 0
    assert result["rejected_readings"][0]["error"] == "Invalid machine_id"
