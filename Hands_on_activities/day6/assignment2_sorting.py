"""Day 6 Assignment 2: Sorting trainee records with key functions."""

from functools import cmp_to_key
from typing import Any


TRAINEES: list[dict[str, Any]] = [
    {"name": "Charlie", "score": 78, "city": "Mumbai"},
    {"name": "Alice", "score": 92, "city": "Chennai"},
    {"name": "Bob", "score": 55, "city": "Chennai"},
    {"name": "Diana", "score": 92, "city": "Bangalore"},
    {"name": "Eve", "score": 67, "city": "Mumbai"},
]


def sort_trainees(
    trainees: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]] | list[str]]:
    """Produce the five required sorting outputs.

    Args:
        trainees: Trainee records with name, score, and city.

    Returns:
        A dictionary containing score order, name order, multi-criteria
        orders, and formatted leaderboard strings.
    """
    score_order = trainees.copy()
    score_order.sort(key=lambda trainee: trainee["score"], reverse=True)

    name_order = sorted(trainees, key=lambda trainee: trainee["name"])

    score_name_order = sorted(
        trainees,
        key=lambda trainee: (-trainee["score"], trainee["name"]),
    )

    city_score_order = sorted(
        trainees,
        key=lambda trainee: (trainee["city"], -trainee["score"]),
    )

    leaderboard = [
        (
            f"Rank {rank}: {trainee['name']} — "
            f"{trainee['score']} ({trainee['city']})"
        )
        for rank, trainee in enumerate(score_name_order, start=1)
    ]

    return {
        "score_order": score_order,
        "name_order": name_order,
        "score_name_order": score_name_order,
        "city_score_order": city_score_order,
        "leaderboard": leaderboard,
    }


def sort_by_passing_status(
    trainees: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Sort passing trainees first, then by score descending.

    Args:
        trainees: Trainee records with name and score.

    Returns:
        A new list with passing trainees first and scores descending.
    """
    def compare(
        first: dict[str, Any], second: dict[str, Any]
    ) -> int:
        """Compare two trainee records using pass status and score."""
        first_pass = first["score"] >= 60
        second_pass = second["score"] >= 60

        if first_pass != second_pass:
            return -1 if first_pass else 1
        if first["score"] != second["score"]:
            return second["score"] - first["score"]
        return (first["name"] > second["name"]) - (
            first["name"] < second["name"]
        )

    return sorted(trainees, key=cmp_to_key(compare))


def main() -> None:
    """Print all Assignment 2 sorting results."""
    results = sort_trainees(TRAINEES)

    for label, value in results.items():
        print(f"\n{label.replace('_', ' ').title()}:")
        for item in value:
            print(item)

    print("\nStretch — passing status first:")
    for trainee in sort_by_passing_status(TRAINEES):
        print(trainee)


if __name__ == "__main__":
    main()


# Reflection:
# Use list.sort() when I own the list and no longer need its previous order.
# It sorts in place and avoids creating another list. Use sorted() when the
# original order must be preserved, for example when displaying a leaderboard
# while keeping the source records in their original import order.
