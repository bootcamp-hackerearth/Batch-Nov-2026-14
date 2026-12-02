import logging
from collections.abc import Callable

import requests
from requests import Response

API_BASE = "https://jsonplaceholder.typicode.com"
logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

SESSION = requests.Session()
SESSION.headers.update({"Accept": "application/json"})


def make_request(
    request_function: Callable[..., Response],
    url: str,
    operation: str,
    timeout: float = 5,
    **kwargs: object,
) -> Response | None:
    try:
        response = request_function(url, timeout=timeout, **kwargs)
        response.raise_for_status()
        return response
    except requests.exceptions.Timeout:
        logger.error("%s: API timed out", operation)
    except requests.exceptions.ConnectionError:
        logger.error("%s: API connection failed", operation)
    except requests.exceptions.HTTPError as error:
        logger.error("%s: bad response: %s", operation, error.response.status_code if error.response is not None else "unknown")
    except requests.exceptions.RequestException:
        logger.exception("%s: request failed", operation)
    return None


def get_user(user_id: int) -> dict | None:
    try:
        response = SESSION.get(f"{API_BASE}/users/{user_id}", timeout=5)
        response.raise_for_status()
        result = response.json()
        return result if isinstance(result, dict) else None
    except requests.exceptions.Timeout:
        logger.error("get_user: API timed out")
    except requests.exceptions.ConnectionError:
        logger.error("get_user: API connection failed")
    except requests.exceptions.HTTPError as error:
        logger.error("get_user: bad response: %s", error.response.status_code if error.response is not None else "unknown")
    except requests.exceptions.RequestException:
        logger.exception("get_user: request failed")
    except ValueError:
        logger.exception("get_user: invalid JSON")
    return None


def create_post(title: str, body: str, user_id: int) -> dict:
    try:
        response = SESSION.post(
            f"{API_BASE}/posts",
            json={"title": title, "body": body, "userId": user_id},
            timeout=5,
        )
        response.raise_for_status()
        result = response.json()
        return result if isinstance(result, dict) else {}
    except requests.exceptions.Timeout:
        logger.error("create_post: API timed out")
    except requests.exceptions.ConnectionError:
        logger.error("create_post: API connection failed")
    except requests.exceptions.HTTPError as error:
        logger.error("create_post: bad response: %s", error.response.status_code if error.response is not None else "unknown")
    except requests.exceptions.RequestException:
        logger.exception("create_post: request failed")
    except ValueError:
        logger.exception("create_post: invalid JSON")
    return {}


def get_all_users() -> list[dict]:
    try:
        response = SESSION.get(f"{API_BASE}/users", timeout=5)
        response.raise_for_status()
        result = response.json()
        return result if isinstance(result, list) else []
    except requests.exceptions.Timeout:
        logger.error("get_all_users: API timed out")
    except requests.exceptions.ConnectionError:
        logger.error("get_all_users: API connection failed")
    except requests.exceptions.HTTPError as error:
        logger.error("get_all_users: bad response: %s", error.response.status_code if error.response is not None else "unknown")
    except requests.exceptions.RequestException:
        logger.exception("get_all_users: request failed")
    except ValueError:
        logger.exception("get_all_users: invalid JSON")
    return []


def main() -> None:
    response = make_request(requests.get, f"{API_BASE}/users", "GET /users")
    if response is not None:
        users = response.json()
        logger.info("Fetched %d users", len(users))

    response = make_request(
        requests.get,
        f"{API_BASE}/users",
        "GET /users?id=3",
        params={"id": 3},
    )
    if response is not None:
        users = response.json()
        if users:
            logger.info("User 3: %s", users[0]["name"])

    response = make_request(
        requests.post,
        f"{API_BASE}/posts",
        "POST /posts",
        json={"title": "Day 13", "body": "Assignment", "userId": 1},
    )
    if response is not None:
        logger.info("Created post %s with status %d", response.json().get("id"), response.status_code)

    response = make_request(
        requests.put,
        f"{API_BASE}/posts/1",
        "PUT /posts/1",
        json={"title": "Updated title", "body": "Updated body", "userId": 1},
    )
    if response is not None:
        logger.info("Updated post with status %d", response.status_code)

    response = make_request(requests.delete, f"{API_BASE}/posts/1", "DELETE /posts/1")
    if response is not None:
        logger.info("Deleted post with status %d", response.status_code)

    make_request(requests.get, f"{API_BASE}/users/9999", "404 test")
    make_request(requests.get, f"{API_BASE}/users", "Timeout test", timeout=0.001)
    make_request(requests.get, "https://no-such-host.invalid", "Connection test")

    user = get_user(1)
    users = get_all_users()
    post = create_post("Session post", "Created through the service", 1)
    logger.info("get_user: %s", user.get("name") if user else None)
    logger.info("get_all_users: %d", len(users))
    logger.info("create_post: %s", post.get("id"))


if __name__ == "__main__":
    main()


# REFLECTION: Without a timeout, a request can keep waiting when the server does not respond. The program can appear stuck instead of handling the failure.
