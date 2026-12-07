from typing import Any
import requests

BASE = "https://example.test/api"


def get_user(user_id: int) -> dict[str, Any] | None:
    try:
        response = requests.get(f"{BASE}/users/{user_id}", timeout=5)
        response.raise_for_status()
        data = response.json()
        if isinstance(data, dict):
            return data
        return None
    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError,
            requests.exceptions.HTTPError, ValueError):
        return None


def create_post(user_id: int, title: str, body: str) -> dict[str, Any] | None:
    payload = {"userId": user_id, "title": title, "body": body}
    try:
        response = requests.post(f"{BASE}/posts", json=payload, timeout=5)
        response.raise_for_status()
        data = response.json()
        if isinstance(data, dict):
            return data
        return None
    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError,
            requests.exceptions.HTTPError, ValueError):
        return None
