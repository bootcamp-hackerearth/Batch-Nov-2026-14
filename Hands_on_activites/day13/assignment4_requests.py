from __future__ import annotations

from functools import wraps
import logging
import os
import time
from typing import Any, Callable, TypeVar

from dotenv import load_dotenv
import requests

load_dotenv()

API_BASE: str = os.environ.get("API_BASE", "https://jsonplaceholder.typicode.com")

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s %(levelname)-8s %(name)s: %(message)s",
)
log = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


def timed(func: F) -> F:
    """Stretch: Decorator logging function execution time in ms at DEBUG level."""

    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed_ms = (time.perf_counter() - start) * 1000
            log.debug("%s completed in %.2f ms", func.__name__, elapsed_ms)

    return wrapper  # type: ignore[return-value]


def run_five_verbs_and_failure_drill() -> None:
    """Task 1: Demonstrate GET, GET+params, POST, PUT, DELETE, and the 3-way failure drill."""
    # 1. GET /users
    try:
        resp = requests.get(f"{API_BASE}/users", timeout=5)
        resp.raise_for_status()
        users = resp.json()
        log.info("fetched %d users", len(users))
    except requests.exceptions.RequestException as exc:
        log.error("GET /users failed: %s", exc)

    # 2. GET /users?id=3 via params=
    try:
        resp = requests.get(f"{API_BASE}/users", params={"id": 3}, timeout=5)
        resp.raise_for_status()
        matched = resp.json()
        if matched:
            log.info("User id=3 name: %s", matched[0]["name"])
    except requests.exceptions.RequestException as exc:
        log.error("GET /users?id=3 failed: %s", exc)

    # 3. POST /posts with json=
    try:
        payload = {"title": "Sprint 1 Done", "body": "Completed Day 13", "userId": 1}
        resp = requests.post(f"{API_BASE}/posts", json=payload, timeout=5)
        resp.raise_for_status()
        created = resp.json()
        log.info("POST /posts status=%d, id=%s", resp.status_code, created.get("id"))
    except requests.exceptions.RequestException as exc:
        log.error("POST /posts failed: %s", exc)

    # 4. PUT /posts/1 with changed title
    try:
        updated_payload = {
            "id": 1,
            "title": "Updated Sprint 1 Title",
            "body": "Updated body",
            "userId": 1,
        }
        resp = requests.put(f"{API_BASE}/posts/1", json=updated_payload, timeout=5)
        resp.raise_for_status()
        log.info("PUT /posts/1 status=%d, new title=%s", resp.status_code, resp.json().get("title"))
    except requests.exceptions.RequestException as exc:
        log.error("PUT /posts/1 failed: %s", exc)

    # 5. DELETE /posts/1
    try:
        resp = requests.delete(f"{API_BASE}/posts/1", timeout=5)
        resp.raise_for_status()
        log.info("DELETE /posts/1 status=%d", resp.status_code)
    except requests.exceptions.RequestException as exc:
        log.error("DELETE /posts/1 failed: %s", exc)

    # Failure drill: 404, Timeout, and ConnectionError caught specifically
    drill_cases = [
        ("404 drill", f"{API_BASE}/users/9999", 5.0),
        ("Timeout drill", f"{API_BASE}/users", 0.001),
        ("ConnectionError drill", "https://no-such-host.invalid", 5.0),
    ]
    for label, url, timeout_val in drill_cases:
        try:
            r = requests.get(url, timeout=timeout_val)
            r.raise_for_status()
        except requests.exceptions.Timeout:
            log.error("[%s] API timed out for %s", label, url)
        except requests.exceptions.ConnectionError:
            log.error("[%s] API unreachable for %s", label, url)
        except requests.exceptions.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            log.error("[%s] bad response: %s", label, status)
        except requests.exceptions.RequestException:
            log.exception("[%s] unexpected HTTP failure for %s", label, url)


# Task 2: Tiny services layer using a shared requests.Session
_session = requests.Session()
_session.headers.update({"Accept": "application/json"})


@timed
def get_all_users() -> list[dict[str, Any]]:
    """Corresponds to Sprint 4 service function: `get_all()`."""
    try:
        resp = _session.get(f"{API_BASE}/users", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException as exc:
        log.error("get_all_users failed: %s", exc)
        return []


@timed
def get_user(user_id: int) -> dict[str, Any] | None:
    """Corresponds to Sprint 4 service function: `get_one(id)`."""
    try:
        resp = _session.get(f"{API_BASE}/users/{user_id}", timeout=5)
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        log.error("get_user(%d) HTTP error: %s", user_id, status)
        return None
    except requests.exceptions.RequestException as exc:
        log.error("get_user(%d) failed: %s", user_id, exc)
        return None


@timed
def create_post(title: str, body: str, user_id: int) -> dict[str, Any]:
    """Corresponds to Sprint 4 service function: `create(payload)`."""
    try:
        resp = _session.post(
            f"{API_BASE}/posts",
            json={"title": title, "body": body, "userId": user_id},
            timeout=5,
        )
        resp.raise_for_status()
        return resp.json()
    except requests.exceptions.RequestException as exc:
        log.error("create_post failed: %s", exc)
        return {}


if __name__ == "__main__":
    run_five_verbs_and_failure_drill()

    all_users = get_all_users()
    log.info("Service get_all_users() returned %d users", len(all_users))

    user_one = get_user(1)
    log.info("Service get_user(1) -> %s", user_one["name"] if user_one else None)

    missing_user = get_user(9999)
    log.info("Service get_user(9999) -> %s", missing_user)

    new_post = create_post("Service Layer Post", "Sent via Session", 1)
    log.info("Service create_post() -> %s", new_post)

