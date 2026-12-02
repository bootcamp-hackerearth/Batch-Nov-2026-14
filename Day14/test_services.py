from pathlib import Path
import sys
from unittest.mock import Mock, patch

import requests

DAY13_DIR = Path(__file__).resolve().parent.parent / "Day13"
sys.path.insert(0, str(DAY13_DIR))

import assignment4_requests as services


def test_get_user_success() -> None:
    fake_response = Mock()
    fake_response.json.return_value = {"id": 3, "name": "Alice"}

    with patch(
        "assignment4_requests.SESSION.get", return_value=fake_response
    ) as mock_get:
        result = services.get_user(3)

    assert result == {"id": 3, "name": "Alice"}
    mock_get.assert_called_once_with(f"{services.API_BASE}/users/3", timeout=5)


def test_get_user_timeout_returns_none() -> None:
    with patch(
        "assignment4_requests.SESSION.get",
        side_effect=requests.exceptions.Timeout,
    ):
        assert services.get_user(3) is None


def test_get_user_connection_error_returns_none() -> None:
    with patch(
        "assignment4_requests.SESSION.get",
        side_effect=requests.exceptions.ConnectionError,
    ):
        assert services.get_user(3) is None


def test_get_user_http_error_returns_none() -> None:
    fake_response = Mock()
    fake_response.status_code = 404
    error = requests.exceptions.HTTPError(response=fake_response)

    with patch("assignment4_requests.SESSION.get", side_effect=error):
        assert services.get_user(3) is None


def test_create_post_sends_expected_data() -> None:
    fake_response = Mock()
    fake_response.json.return_value = {"id": 101, "title": "Hello"}
    payload = {"title": "Hello", "body": "Test body", "userId": 1}

    with patch(
        "assignment4_requests.SESSION.post", return_value=fake_response
    ) as mock_post:
        result = services.create_post("Hello", "Test body", 1)

    assert result == {"id": 101, "title": "Hello"}
    mock_post.assert_called_once_with(
        f"{services.API_BASE}/posts", json=payload, timeout=5
    )


def test_get_user_invalid_json_returns_none() -> None:
    fake_response = Mock()
    fake_response.json.side_effect = ValueError("invalid JSON")

    with patch("assignment4_requests.SESSION.get", return_value=fake_response):
        assert services.get_user(3) is None

def test_get_all_users_connection_error_returns_empty_list() -> None:
    with patch(
        "assignment4_requests.SESSION.get",
        side_effect=requests.exceptions.ConnectionError,
    ):
        assert services.get_all_users() == []

# REFLECTION: Mocking removes unreliable internet connections and slow real servers.
# It also makes test responses repeatable without using the network.

# Before: 34% coverage, 69 statements missing.
# After: 39% coverage, 63 statements missing.
# Added a test for the get_all_users ConnectionError branch.
# Next, I would test the create_post error-handling branch.