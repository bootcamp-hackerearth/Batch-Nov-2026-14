
import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_unknown_machine(client):

    response = client.get(
        "/api/v1/oee?machine_id=M999"
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "Machine not found"


def test_invalid_from_date(client):

    response = client.get(
        "/api/v1/oee?from=invalid-date"
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "Invalid date format. Use YYYY-MM-DD"
    )


def test_invalid_to_date(client):

    response = client.get(
        "/api/v1/oee?to=invalid-date"
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "Invalid date format. Use YYYY-MM-DD"
    )


def test_from_date_after_to_date(client):

    response = client.get(
        "/api/v1/oee?from=2026-12-20&to=2026-12-10"
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == (
        "From date cannot be after to date"
    )


def test_valid_machine_filter(client):

    response = client.get(
        "/api/v1/oee?machine_id=M001"
    )

    assert response.status_code == 200
    assert "reports" in response.get_json()


def test_valid_date_range(client):

    response = client.get(
        "/api/v1/oee?from=2026-12-01&to=2026-12-31"
    )

    assert response.status_code == 200
    assert "reports" in response.get_json()


def test_oee_without_filters(client):

    response = client.get("/api/v1/oee")

    assert response.status_code == 200
    assert "reports" in response.get_json()
