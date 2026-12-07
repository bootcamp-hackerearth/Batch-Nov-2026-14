from unittest.mock import Mock, patch
import requests
from toolkit import services


def test_get_user_success():
    fake_response = Mock()
    fake_response.json.return_value = {"id": 3, "name": "Alice"}
    with patch("toolkit.services.requests.get", return_value=fake_response) as mock_get:
        result = services.get_user(3)
    assert result == {"id": 3, "name": "Alice"}
    mock_get.assert_called_once_with("https://example.test/api/users/3", timeout=5)


def test_get_user_timeout_returns_none():
    with patch("toolkit.services.requests.get", side_effect=requests.exceptions.Timeout):
        assert services.get_user(3) is None


def test_get_user_connection_error_returns_none():
    with patch("toolkit.services.requests.get", side_effect=requests.exceptions.ConnectionError):
        assert services.get_user(3) is None


def test_create_post_verifies_request():
    fake_response = Mock()
    fake_response.json.return_value = {"id": 10, "title": "Day 14"}
    payload = {"userId": 3, "title": "Day 14", "body": "Testing mocks"}
    with patch("toolkit.services.requests.post", return_value=fake_response) as mock_post:
        result = services.create_post(3, "Day 14", "Testing mocks")
    assert result == {"id": 10, "title": "Day 14"}
    mock_post.assert_called_once_with("https://example.test/api/posts", json=payload, timeout=5)


def test_get_user_http_error_returns_none():
    fake_response = Mock()
    fake_response.raise_for_status.side_effect = requests.exceptions.HTTPError
    with patch("toolkit.services.requests.get", return_value=fake_response):
        assert services.get_user(3) is None


def test_get_user_retry_style_side_effect_sequence():
    fake_response = Mock()
    fake_response.json.return_value = {"id": 3, "name": "Alice"}
    with patch("toolkit.services.requests.get",
               side_effect=[requests.exceptions.Timeout, fake_response]) as mock_get:
        # A simple explicit retry loop demonstrates fail-then-succeed scripting.
        result = None
        for _ in range(2):
            result = services.get_user(3)
            if result is not None:
                break
    assert result == {"id": 3, "name": "Alice"}
    assert mock_get.call_count == 2


def test_get_user_non_dict_json_returns_none():
    fake_response = Mock()
    fake_response.json.return_value = ["not", "a", "dict"]
    with patch("toolkit.services.requests.get", return_value=fake_response):
        assert services.get_user(3) is None


def test_create_post_connection_error_returns_none():
    with patch("toolkit.services.requests.post", side_effect=requests.exceptions.ConnectionError):
        assert services.create_post(3, "title", "body") is None


def test_create_post_non_dict_json_returns_none():
    fake_response = Mock()
    fake_response.json.return_value = ["not", "a", "dict"]
    with patch("toolkit.services.requests.post", return_value=fake_response):
        assert services.create_post(3, "title", "body") is None
