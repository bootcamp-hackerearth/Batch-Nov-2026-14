
import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_unknown_machine_filter(client):

    response = client.get(
        "/api/v1/stops?machine_id=M999"
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "Machine not found"


def test_valid_machine_filter(client):

    response = client.get(
        "/api/v1/stops?machine_id=M001"
    )

    assert response.status_code == 200
    assert "stops" in response.get_json()


def test_all_stops_without_filter(client):

    response = client.get("/api/v1/stops")

    assert response.status_code == 200
    assert "stops" in response.get_json()
