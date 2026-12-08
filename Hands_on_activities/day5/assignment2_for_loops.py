"""Day 5 Assignment 2: for loops, range(), enumerate(), and zip()."""

from collections.abc import Callable
from typing import Any


def sprint_report(
    sprint_num: int, tasks: list[str], statuses: list[str]
) -> list[str]:
    """Build formatted report lines for a sprint.

    Args:
        sprint_num: Sprint number to display.
        tasks: Task names.
        statuses: Corresponding task statuses.

    Returns:
        One formatted report line for each task.

    Raises:
        ValueError: If task and status list lengths differ.
    """
    if len(tasks) != len(statuses):
        raise ValueError("tasks and statuses must have the same length")

    return [
        f"Sprint {sprint_num} · Task {number}: {task} — [{status.upper()}]"
        for number, (task, status) in enumerate(zip(tasks, statuses), start=1)
    ]


def fibonacci(n: int) -> list[int]:
    """Return the first n Fibonacci numbers using a for loop.

    Args:
        n: Number of Fibonacci values requested.

    Returns:
        The first n values in the Fibonacci sequence.

    Raises:
        ValueError: If n is less than 1.
    """
    if n < 1:
        raise ValueError("n must be at least 1")

    sequence: list[int] = []
    first, second = 0, 1

    for _ in range(n):
        sequence.append(first)
        first, second = second, first + second

    return sequence


def build_leaderboard(
    names: list[str] | list[dict[str, Any]],
    scores: list[int] | None = None,
    key: Callable[[dict[str, Any]], int] | None = None,
) -> list[str]:
    """Build a descending leaderboard with ranks and medal symbols.

    Args:
        names: Trainee names, or trainee dictionaries when key is supplied.
        scores: Scores corresponding to names in the standard form.
        key: Optional function that extracts a score from each dictionary.

    Returns:
        Formatted leaderboard lines.

    Raises:
        ValueError: If standard-form names and scores have different lengths,
            or if neither scores nor key is supplied.
    """
    if key is not None:
        if scores is not None:
            raise ValueError("Do not provide scores when using key")
        records = [
            (str(trainee["name"]), key(trainee))
            for trainee in names
            if isinstance(trainee, dict)
        ]
    else:
        if scores is None or len(names) != len(scores):
            raise ValueError("names and scores must have the same length")
        records = [
            (str(name), score)
            for name, score in zip(names, scores)
        ]

    records.sort(key=lambda item: item[1], reverse=True)

    leaderboard: list[str] = []
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}

    for rank, (name, score) in enumerate(records, start=1):
        medal = medals.get(rank, "    ")
        leaderboard.append(f"{medal} Rank {rank}: {name:<8} — {score} pts")

    return leaderboard


def main() -> None:
    """Run sample checks for all Assignment 2 tasks."""
    print("Sprint report:")
    for line in sprint_report(
        1, ["Git setup", "Venv config"], ["done", "done"]
    ):
        print(line)

    print("Fibonacci:", fibonacci(8))

    print("Leaderboard:")
    for line in build_leaderboard(
        ["Alice", "Bob", "Charlie", "Diana"], [78, 92, 85, 61]
    ):
        print(line)

    # Stretch example: rank dictionaries using a key function.
    trainees = [
        {"name": "Alice", "score": 78},
        {"name": "Bob", "score": 92},
    ]
    print("Dictionary leaderboard:")
    for line in build_leaderboard(trainees, key=lambda trainee: trainee["score"]):
        print(line)


if __name__ == "__main__":
    main()


# Reflection:
# range(len(items)) is useful when the loop must update items by index, for
# example swapping items[i] with items[i + 1] in the same list. enumerate()
# gives an index and value, while zip() pairs values from separate iterables.
