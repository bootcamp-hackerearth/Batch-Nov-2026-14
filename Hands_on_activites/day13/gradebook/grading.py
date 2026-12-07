from __future__ import annotations

from gradebook.parsing import PASS_MARK


def grade(score: int) -> str:
    """Return letter grade for a numeric score."""
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= PASS_MARK:
        return "D"
    return "F"


def passing(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    """Return only records meeting or exceeding PASS_MARK."""
    return [(name, score) for name, score in records if score >= PASS_MARK]


# Proof of __main__ guard:
# 1. Running `python -m gradebook.grading` executes the self-demo below.
# 2. Importing this module inside `gradebook/__init__.py` or `run.py` skips this block completely.
if __name__ == "__main__":
    sample = [("Alice", 92), ("Bob", 55)]
    print("Grade 92:", grade(92))
    print("Passing:", passing(sample))