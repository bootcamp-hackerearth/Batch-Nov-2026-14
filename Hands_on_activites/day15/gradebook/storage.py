from __future__ import annotations

import json
import os
from pathlib import Path

from gradebook.errors import ScoreRangeError, StorageError
from gradebook.models import TraineeRecord

DEFAULT_STATE_FILE: str = os.environ.get("STATE_FILE", "gradebook_state.json")


def save(records: list[TraineeRecord], path: str | Path = DEFAULT_STATE_FILE) -> Path:
    """Persist trainee records to disk as JSON."""
    target = Path(path)
    payload = [rec.to_dict() for rec in records]
    try:
        target.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    except OSError as exc:
        raise StorageError(f"failed to write state to {target}: {exc}") from exc
    return target


def load(path: str | Path = DEFAULT_STATE_FILE) -> list[TraineeRecord]:
    """Restore trainee records from a JSON state file (returns [] if not yet created)."""
    target = Path(path)
    if not target.exists():
        return []
    try:
        raw_items = json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(raw_items, list):
            raise StorageError(f"corrupt state format in {target}")
        return [TraineeRecord.from_dict(item) for item in raw_items]
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError, ScoreRangeError) as exc:
        raise StorageError(f"failed to load state from {target}: {exc}") from exc