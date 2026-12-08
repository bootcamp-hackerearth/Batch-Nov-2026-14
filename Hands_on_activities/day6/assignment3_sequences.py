"""Day 6 Assignment 3: Shallow/deep copying and iteration patterns."""

import copy
from typing import Any


def demonstrate_copying() -> None:
    """Show aliasing, shallow copying, and deep copying on a nested list."""
    matrix = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    alias = matrix
    shallow = matrix.copy()
    deep = copy.deepcopy(matrix)

    matrix[0][0] = 99

    print("Original matrix:", matrix)
    print("Alias:", alias)
    print("Shallow copy:", shallow)
    print("Deep copy:", deep)


def safe_process(records: list[list[int]]) -> list[list[int]]:
    """Deep-copy nested records, sort each inner list, and return the copy.

    Args:
        records: Nested list of integer records.

    Returns:
        An independent nested list with each inner list sorted.
    """
    processed = copy.deepcopy(records)
    for record in processed:
        record.sort()
    return processed


def ranked_pairs(names: list[str], scores: list[int]) -> list[str]:
    """Pair names and scores and add one-based rank numbers.

    Args:
        names: Trainee names.
        scores: Corresponding scores.

    Returns:
        Formatted ranked strings.

    Raises:
        ValueError: If the two input lists have different lengths.
    """
    if len(names) != len(scores):
        raise ValueError("names and scores must have the same length")

    return [
        f"{rank}. {name}: {score}"
        for rank, (name, score) in enumerate(zip(names, scores), start=1)
    ]


def check_batch(scores: list[int]) -> dict[str, bool]:
    """Check distinction, pass, and minimum-score conditions.

    Args:
        scores: Scores for a batch of trainees.

    Returns:
        Boolean results for any distinction, all pass, and all above 40.
    """
    return {
        "any_distinction": any(score >= 90 for score in scores),
        "all_pass": all(score >= 60 for score in scores),
        "all_above_40": all(score > 40 for score in scores),
    }


def flatten(matrix: list[list[int]]) -> list[int]:
    """Flatten a two-dimensional list into a one-dimensional list.

    Args:
        matrix: A nested list of integers.

    Returns:
        All values in row order as one list.
    """
    return [value for row in matrix for value in row]


def main() -> None:
    """Run Assignment 3 demonstrations and sample outputs."""
    demonstrate_copying()

    original = [[3, 1, 2], [9, 7, 8]]
    processed = safe_process(original)
    print("\nOriginal after safe_process:", original)
    print("Processed copy:", processed)

    print(
        "\nRanked pairs:",
        ranked_pairs(["Alice", "Bob", "Charlie"], [92, 55, 78]),
    )
    print("Batch checks:", check_batch([85, 92, 67, 78, 96, 55]))
    print("Flattened:", flatten([[1, 2, 3], [4, 5, 6], [7, 8, 9]]))


if __name__ == "__main__":
    main()


# Reflection:
# An alias (b = a) points to the exact same object. A shallow copy creates a
# new outer list but still shares inner lists. A deep copy recursively copies
# nested mutable objects too. Use deepcopy when processing nested records must
# not change the caller's original data.
