"""Assignment 4 - Booleans and None: Validation and Filtering.

Demonstrates falsy checks, short-circuit defaults, and safe lookup.
"""

from typing import TypedDict


class Trainee(TypedDict):
    """Represent a trainee record."""

    name: str
    score: int


def is_empty_input(value: str | None) -> bool:
    """Return True when input is None, empty, or whitespace-only.

    Args:
        value: Input string or None.

    Returns:
        True if the input is empty.
    """
    return not (value and value.strip())


def get_display_name(
    name: str | None, default: str = "Anonymous"
) -> str:
    """Return a cleaned name or a default using short-circuit evaluation.

    Args:
        name: Optional input name.
        default: Name to use when input is empty.

    Returns:
        Cleaned name or default.
    """
    return (name and name.strip()) or default


def count_passing(scores: list[int], threshold: int = 60) -> int:
    """Count scores greater than or equal to the threshold.

    Args:
        scores: List of trainee scores.
        threshold: Minimum passing score.

    Returns:
        Number of passing scores.
    """
    return sum(score >= threshold for score in scores)


def find_trainee(
    name: str, trainees: list[Trainee]
) -> Trainee | None:
    """Find a trainee by name without case sensitivity.

    Args:
        name: Name to search for.
        trainees: List of trainee records.

    Returns:
        Matching trainee dictionary or None if not found.
    """
    target = name.casefold()

    for trainee in trainees:
        if trainee["name"].casefold() == target:
            return trainee

    return None


def describe_trainee(
    name: str, trainees: list[Trainee]
) -> str:
    """Describe a trainee lookup result using a None check.

    Args:
        name: Name to search for.
        trainees: List of trainee records.

    Returns:
        Trainee details or a not-found message.
    """
    trainee = find_trainee(name, trainees)

    if trainee is None:
        return f"{name} not found in the batch"

    status = "PASS" if trainee["score"] >= 60 else "FAIL"
    return f"{trainee['name']}: {trainee['score']} ({status})"


def main() -> None:
    """Run all Assignment 4 examples.

    Returns:
        None.
    """
    print("=== Empty Input Checks ===")
    print(is_empty_input(None))
    print(is_empty_input(""))
    print(is_empty_input(" "))
    print(is_empty_input("Alice"))

    print("\n=== Display Name ===")
    print(get_display_name(None))
    print(get_display_name(""))
    print(get_display_name("Bob"))

    print("\n=== Passing Count ===")
    print(count_passing([85, 42, 91, 67, 78, 55, 96]))

    print("\n=== Safe Trainee Lookup ===")
    trainees: list[Trainee] = [
        {"name": "Alice", "score": 92},
        {"name": "Bob", "score": 55},
    ]

    print(find_trainee("alice", trainees))
    print(find_trainee("charlie", trainees))
    print(describe_trainee("alice", trainees))
    print(describe_trainee("charlie", trainees))


if __name__ == "__main__":
    main()
