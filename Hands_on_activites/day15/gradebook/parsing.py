from __future__ import annotations

import logging
from pathlib import Path

from gradebook.errors import RecordFormatError, ScoreRangeError
from gradebook.models import TraineeRecord

log = logging.getLogger(__name__)


def parse_line(raw: str) -> TraineeRecord:
    """Parse a 'name:score' line into a validated TraineeRecord."""
    if ":" not in raw:
        raise RecordFormatError(f"missing ':' separator in {raw!r}")

    name_part, score_part = raw.split(":", maxsplit=1)
    name = name_part.strip()
    if not name:
        raise RecordFormatError(f"missing trainee name in {raw!r}")

    try:
        score = int(score_part.strip())
    except ValueError as exc:
        raise RecordFormatError(f"invalid integer score in {raw!r}") from exc

    return TraineeRecord(name=name, score=score)


def load_file(path: str | Path) -> tuple[list[TraineeRecord], int]:
    """Load valid records from a file, skipping and logging malformed rows."""
    file_path = Path(path)
    if not file_path.exists():
        raise RecordFormatError(f"input file not found: {file_path}")

    records: list[TraineeRecord] = []
    skipped = 0

    for line_no, raw_line in enumerate(
        file_path.read_text(encoding="utf-8").splitlines(), start=1
    ):
        stripped = raw_line.strip()
        if not stripped:
            continue
        try:
            records.append(parse_line(stripped))
        except (RecordFormatError, ScoreRangeError) as exc:
            skipped += 1
            log.warning("Skipping line %d (%r): %s", line_no, stripped, exc)

    return records, skipped


