from __future__ import annotations

import logging
import os
from typing import Any

import requests

API_BASE: str = os.environ.get("API_BASE", "https://jsonplaceholder.typicode.com")
log = logging.getLogger(__name__)

_session = requests.Session()
_session.headers.update({"Accept": "application/json"})


def fetch(trainee_id: int) -> dict[str, Any] | None:
    """Fetch a supplementary trainee profile from the external API; return None on failure."""
    url = f"{API_BASE}/users/{trainee_id}"
    try:
        resp = _session.get(url, timeout=5)
        resp.raise_for_status()
        data: dict[str, Any] = resp.json()
        return data
    except requests.exceptions.Timeout:
        log.error("fetch(%d) timed out after 5s", trainee_id)
        return None
    except requests.exceptions.ConnectionError:
        log.error("fetch(%d) failed: API unreachable", trainee_id)
        return None
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        log.error("fetch(%d) failed with HTTP status %s", trainee_id, status)
        return None
    except (requests.exceptions.RequestException, ValueError):
        log.exception("fetch(%d) encountered an unexpected HTTP/JSON failure", trainee_id)
        return None


