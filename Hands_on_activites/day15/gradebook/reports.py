from __future__ import annotations

from typing import Any

from gradebook.models import PASS_MARK, TraineeRecord


def list_records(
    records: list[TraineeRecord],
    passing_only: bool = False,
    sort_by: str = "score",
) -> list[TraineeRecord]:
    """Filter and sort records (default: score descending; optional: name ascending)."""
    filtered = [r for r in records if not passing_only or r.score >= PASS_MARK]
    if sort_by == "name":
        return sorted(filtered, key=lambda r: r.name)
    return sorted(filtered, key=lambda r: r.score, reverse=True)


def summarise(records: list[TraineeRecord]) -> dict[str, Any]:
    """Compute count, mean, min, max, and letter-grade distribution."""
    grade_counts: dict[str, int] = {"A": 0, "B": 0, "C": 0, "D": 0, "F": 0}
    if not records:
        return {"count": 0, "mean": 0.0, "min": 0, "max": 0, "grades": grade_counts}

    scores = [r.score for r in records]
    for rec in records:
        grade_counts[rec.grade] = grade_counts.get(rec.grade, 0) + 1

    active_grades = {k: v for k, v in grade_counts.items() if v > 0}
    return {
        "count": len(records),
        "mean": round(sum(scores) / len(scores), 1),
        "min": min(scores),
        "max": max(scores),
        "grades": active_grades,
    }