"""
Assignment 5 — Tuples and Named Tuples
UST ELEVATE · Pre-Onboarding Python Full-Stack Program
Day 7 · Sprint 1, Week 2
"""
from collections import namedtuple

# Named tuple type — defined at module level so it is importable
TraineeResult = namedtuple("TraineeResult", ["name", "score", "grade", "status"])


def _grade_and_status(score: int) -> tuple[str, str]:
    """Derive a letter grade and pass/fail status from a numeric score.

    Args:
        score: Numeric score in the range 0–100.

    Returns:
        Tuple of (grade_letter, 'pass' | 'fail').
    """
    if score >= 90:
        return "A", "pass"
    elif score >= 75:
        return "B", "pass"
    elif score >= 60:
        return "C", "pass"
    elif score >= 50:
        return "D", "fail"
    else:
        return "F", "fail"


def parse_record(raw: str) -> tuple[str, int]:
    """Parse a 'Name:score' string into a (name, score) tuple.

    Args:
        raw: Input string in the format 'Alice:92'.

    Returns:
        A (name, score) tuple.

    Raises:
        ValueError: If the format is wrong or the score is not an integer.
    """
    parts = raw.split(":")
    if len(parts) != 2:
        raise ValueError(f"Expected 'Name:score' format, got: '{raw}'")
    name, score_str = parts
    name = name.strip()
    if not name:
        raise ValueError("Name portion cannot be empty.")
    try:
        score = int(score_str.strip())
    except ValueError:
        raise ValueError(f"Score '{score_str.strip()}' is not a valid integer.")
    return name, score


def classify(name: str, score: int) -> TraineeResult:
    """Build a TraineeResult named tuple from a name and numeric score.

    Args:
        name: Trainee's name.
        score: Numeric score (0–100).

    Returns:
        A TraineeResult named tuple with name, score, grade, and status fields.
    """
    grade, status = _grade_and_status(score)
    return TraineeResult(name=name, score=score, grade=grade, status=status)


def from_pairs(pairs: list[tuple[str, int]]) -> list[TraineeResult]:
    """Convert a list of (name, score) tuples into a list of TraineeResult records.

    Args:
        pairs: List of (name, score) tuples.

    Returns:
        List of TraineeResult named tuples, one per input pair.
    """
    return [classify(name, score) for name, score in pairs]


def main() -> None:
    """Run all Assignment 5 demonstrations."""
    print("=== parse_record ===")
    print(parse_record("Alice:92"))   # ('Alice', 92)
    print(parse_record("Bob:55"))     # ('Bob', 55)
    try:
        parse_record("BadInput")
    except ValueError as e:
        print(f"ValueError: {e}")

    print("\n=== classify ===")
    r = classify("Alice", 92)
    print(r)                         # TraineeResult(name='Alice', score=92, grade='A', status='pass')
    print(r.name, r.grade, r.status) # Alice A pass
    print(r[0], r[1])                # access by index: Alice 92
    print(r._asdict())               # {'name': 'Alice', 'score': 92, 'grade': 'A', 'status': 'pass'}

    print("\n=== from_pairs ===")
    pairs = [("Alice", 92), ("Bob", 55), ("Charlie", 78), ("Diana", 45)]
    results = from_pairs(pairs)
    for tr in results:
        print(f"  {tr.name:<10} score={tr.score:>3}  grade={tr.grade}  status={tr.status}")

    # ★ Stretch: extended unpacking in a single assignment line
    print("\n=== Stretch: extended unpacking ===")
    scores = [92, 55, 78, 88, 96, 45, 67]
    first, *middle, last = scores
    print(f"first={first}, last={last}, middle={middle}")
    # first=92, last=67, middle=[55, 78, 88, 96, 45]

    # Bonus: swap two variables the Pythonic way
    a, b = 10, 20
    a, b = b, a
    print(f"After swap: a={a}, b={b}")  # a=20, b=10


if __name__ == "__main__":
    main()
