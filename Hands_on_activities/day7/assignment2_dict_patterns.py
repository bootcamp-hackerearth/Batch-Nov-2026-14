"""
Assignment 2 — Dict Patterns: Merging, Nested Dicts, Comprehensions
UST ELEVATE · Pre-Onboarding Python Full-Stack Program
Day 7 · Sprint 1, Week 2
"""
from functools import reduce

TRAINEES: dict[str, dict] = {
    "T001": {
        "name": "Priya",
        "dept": "Python",
        "scores": {"week1": 88, "week2": 92, "week3": 78},
    },
    "T002": {
        "name": "Rohan",
        "dept": "Python",
        "scores": {"week1": 55, "week2": 62, "week3": 70},
    },
    "T003": {
        "name": "Sneha",
        "dept": ".NET",
        "scores": {"week1": 90, "week2": 87, "week3": 95},
    },
    "T004": {
        "name": "Aditya",
        "dept": ".NET",
        "scores": {"week1": 45, "week2": 50, "week3": 58},
    },
}


# ── Task 1: Nested dict manipulation ────────────────────────────────────────

def get_average(trainee_id: str) -> float:
    """Return the average score across all weeks for a trainee.

    Args:
        trainee_id: The trainee identifier (e.g. 'T001').

    Returns:
        Mean of all weekly scores rounded to 1 decimal place.

    Raises:
        ValueError: If trainee_id is not found in TRAINEES.
    """
    record = TRAINEES.get(trainee_id)
    if record is None:
        raise ValueError(f"Trainee '{trainee_id}' not found.")
    scores = record.get("scores", {})
    values = list(scores.values())
    return round(sum(values) / len(values), 1)


def top_week(trainee_id: str) -> tuple[str, int]:
    """Return (week_name, score) for the highest-scoring week.

    Args:
        trainee_id: The trainee identifier.

    Returns:
        A (week_name, score) tuple for the best week.

    Raises:
        ValueError: If trainee_id is not found in TRAINEES.
    """
    record = TRAINEES.get(trainee_id)
    if record is None:
        raise ValueError(f"Trainee '{trainee_id}' not found.")
    scores = record.get("scores", {})
    return max(scores.items(), key=lambda kv: kv[1])


def add_score(trainee_id: str, week: str, score: int) -> None:
    """Add a new weekly score to an existing trainee's record.

    Args:
        trainee_id: The trainee identifier.
        week: Week label to add (e.g. 'week4').
        score: Integer score for that week.

    Raises:
        ValueError: If trainee_id is not found in TRAINEES.
    """
    record = TRAINEES.get(trainee_id)
    if record is None:
        raise ValueError(f"Trainee '{trainee_id}' not found.")
    record["scores"][week] = score


def safe_nested_get(data: dict, *keys: str, default=None) -> object:
    """Safely retrieve a deeply nested value by traversing multiple keys.

    Args:
        data: The root dictionary to start from.
        *keys: Sequence of keys to traverse in order.
        default: Value returned when any key is absent. Defaults to None.

    Returns:
        The nested value, or default if any key is missing.
    """
    current = data
    for key in keys:
        if not isinstance(current, dict):
            return default
        _sentinel = object()
        current = current.get(key, _sentinel)
        if current is _sentinel:
            return default
    return current


# ── Task 2: Dict comprehensions ─────────────────────────────────────────────

def averages_dict() -> dict[str, float]:
    """Return {trainee_id: average_score} for every trainee.

    Returns:
        Dict mapping each trainee ID to their rounded average score.
    """
    return {tid: get_average(tid) for tid in TRAINEES}


def dept_filter(dept: str) -> dict[str, str]:
    """Return {trainee_id: name} for all trainees in the given department.

    Args:
        dept: Department name to filter by (e.g. 'Python', '.NET').

    Returns:
        Dict of matching trainee IDs to their names.
    """
    return {
        tid: record["name"]
        for tid, record in TRAINEES.items()
        if record.get("dept") == dept
    }


def score_lookup() -> dict[str, dict[str, int]]:
    """Return {trainee_name: scores_dict} inverted from TRAINEES.

    Returns:
        Dict mapping each trainee's name to their scores dict.
    """
    return {record["name"]: record["scores"] for record in TRAINEES.values()}


def top_performers(threshold: float = 75.0) -> dict[str, float]:
    """Return {trainee_id: avg} for trainees whose average exceeds threshold.

    Args:
        threshold: Minimum average score required. Defaults to 75.0.

    Returns:
        Dict of qualifying trainee IDs mapped to their average scores.
    """
    return {tid: avg for tid, avg in averages_dict().items() if avg > threshold}


# ★ Stretch
def merge_and_override(base: dict, *overrides: dict) -> dict:
    """Merge base with any number of override dicts; later dicts win on conflicts.

    Does not modify any input dict.

    Args:
        base: The starting dict.
        *overrides: Additional dicts applied left to right.

    Returns:
        A new merged dict.
    """
    return reduce(lambda acc, d: acc | d, overrides, dict(base))


def main() -> None:
    """Run all Assignment 2 demonstrations."""
    print("=== get_average ===")
    print(get_average("T001"))  # 86.0
    print(get_average("T002"))  # 62.3

    print("\n=== top_week ===")
    print(top_week("T001"))  # ('week2', 92)
    print(top_week("T003"))  # ('week3', 95)

    print("\n=== add_score ===")
    add_score("T001", "week4", 95)
    print(TRAINEES["T001"]["scores"])  # includes week4: 95

    print("\n=== safe_nested_get ===")
    print(safe_nested_get(TRAINEES, "T001", "scores", "week1"))              # 88
    print(safe_nested_get(TRAINEES, "T001", "scores", "week99", default=0))  # 0
    print(safe_nested_get(TRAINEES, "T099", "scores", "week1", default=-1))  # -1

    print("\n=== averages_dict ===")
    print(averages_dict())
    # {'T001': 86.0, 'T002': 62.3, 'T003': 90.7, 'T004': 51.0}

    print("\n=== dept_filter ===")
    print(dept_filter(".NET"))  # {'T003': 'Sneha', 'T004': 'Aditya'}

    print("\n=== score_lookup ===")
    for name, scores in score_lookup().items():
        print(f"  {name}: {scores}")

    print("\n=== top_performers ===")
    print(top_performers(75.0))  # {'T001': 86.0, 'T003': 90.7}

    print("\n=== merge_and_override (stretch) ===")
    base = {"a": 1, "b": 2}
    result = merge_and_override(base, {"b": 10}, {"c": 3})
    print(result)   # {'a': 1, 'b': 10, 'c': 3}
    print(base)     # unchanged: {'a': 1, 'b': 2}


if __name__ == "__main__":
    main()
