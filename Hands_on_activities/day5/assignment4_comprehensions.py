"""Day 5 Assignment 4: list, dict, set, and generator comprehensions."""

from typing import Any


TRAINEES: list[dict[str, Any]] = [
    {"name": "  priya  ", "score": 88, "enrolled": True, "city": "Chennai"},
    {"name": "RAHUL", "score": 54, "enrolled": True, "city": "Bangalore"},
    {"name": " Sneha", "score": 91, "enrolled": False, "city": "Chennai"},
    {"name": "arjun", "score": 73, "enrolled": True, "city": "Mumbai"},
    {"name": " MEERA  ", "score": 47, "enrolled": True, "city": "Chennai"},
]


def transform_trainees(
    trainees: list[dict[str, Any]],
) -> dict[str, Any]:
    """Create the five required trainee transformations.

    Args:
        trainees: Trainee records containing name, score, enrolled, and city.

    Returns:
        A dictionary containing cleaned names, enrolled scores, passed lookup,
        unique enrolled cities, and enrolled trainee statuses.
    """
    # Loop equivalent:
    # cleaned_names_loop = []
    # for trainee in trainees:
    #     cleaned_names_loop.append(trainee["name"].strip().title())
    cleaned_names = [trainee["name"].strip().title() for trainee in trainees]

    # Loop equivalent:
    # enrolled_scores_loop = []
    # for trainee in trainees:
    #     if trainee["enrolled"]:
    #         enrolled_scores_loop.append(trainee["score"])
    enrolled_scores = [
        trainee["score"] for trainee in trainees if trainee["enrolled"]
    ]

    # Loop equivalent:
    # passed_lookup_loop = {}
    # for trainee in trainees:
    #     if trainee["enrolled"] and trainee["score"] >= 60:
    #         passed_lookup_loop[trainee["name"].strip().title()] = trainee["score"]
    passed_lookup = {
        trainee["name"].strip().title(): trainee["score"]
        for trainee in trainees
        if trainee["enrolled"] and trainee["score"] >= 60
    }

    # Loop equivalent:
    # cities_loop = set()
    # for trainee in trainees:
    #     if trainee["enrolled"]:
    #         cities_loop.add(trainee["city"])
    unique_cities = {
        trainee["city"] for trainee in trainees if trainee["enrolled"]
    }

    # Loop equivalent:
    # statuses_loop = []
    # for trainee in trainees:
    #     if trainee["enrolled"]:
    #         status = "PASS" if trainee["score"] >= 60 else "FAIL"
    #         statuses_loop.append((trainee["name"].strip().title(), status))
    statuses = [
        (
            trainee["name"].strip().title(),
            "PASS" if trainee["score"] >= 60 else "FAIL",
        )
        for trainee in trainees
        if trainee["enrolled"]
    ]

    return {
        "cleaned_names": cleaned_names,
        "enrolled_scores": enrolled_scores,
        "passed_lookup": passed_lookup,
        "unique_cities": unique_cities,
        "statuses": statuses,
    }


def aggregate_trainees(trainees: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate aggregate values using generator expressions.

    Args:
        trainees: Trainee records containing name, score, and enrolled fields.

    Returns:
        Total score, pass count, average, all-names check, and any-high-score check.
    """
    total_score = sum(
        trainee["score"] for trainee in trainees if trainee["enrolled"]
    )
    passed_count = sum(
        1
        for trainee in trainees
        if trainee["enrolled"] and trainee["score"] >= 60
    )
    enrolled_count = sum(1 for trainee in trainees if trainee["enrolled"])
    average_score = (
        total_score / enrolled_count if enrolled_count else 0.0
    )
    all_names_long = all(
        len(trainee["name"].strip()) > 3
        for trainee in trainees
        if trainee["enrolled"]
    )
    any_distinction = any(
        trainee["score"] >= 90
        for trainee in trainees
        if trainee["enrolled"]
    )

    return {
        "total_score": total_score,
        "passed_count": passed_count,
        "average_score": average_score,
        "all_names_long": all_names_long,
        "any_score_90_or_above": any_distinction,
    }


def judgment_call() -> dict[str, Any]:
    """Demonstrate choosing comprehensions for simple transformations.

    Returns:
        Results for the three comprehension-versus-loop scenarios.
    """
    sentence = "the quick brown fox jumps over the lazy dog"

    # A list comprehension is suitable for this simple filter and transform.
    long_words = [word.upper() for word in sentence.split() if len(word) > 4]

    # A dict comprehension directly builds the required name-to-outcome mapping.
    certificate_status = {
        trainee["name"].strip().title(): (
            "certificate" if trainee["score"] >= 60 else "remediation"
        )
        for trainee in TRAINEES
        if trainee["enrolled"]
    }

    data = [
        {"name": "Alice", "modules": ["Git", "Python"]},
        {"name": "Bob", "modules": ["Git", "Agile"]},
    ]

    # A nested comprehension flattens the simple name/module combinations.
    trainee_modules = [
        (trainee["name"], module)
        for trainee in data
        for module in trainee["modules"]
    ]

    # Stretch: equivalent nested loop, often easier to follow for beginners.
    trainee_modules_loop: list[tuple[str, str]] = []
    for trainee in data:
        for module in trainee["modules"]:
            trainee_modules_loop.append((trainee["name"], module))

    return {
        "long_words": long_words,
        "certificate_status": certificate_status,
        "trainee_modules": trainee_modules,
        "trainee_modules_loop": trainee_modules_loop,
    }


def main() -> None:
    """Run all Assignment 4 transformations and display their results."""
    print("Task 1:", transform_trainees(TRAINEES))
    print("Task 2:", aggregate_trainees(TRAINEES))
    print("Task 3:", judgment_call())


if __name__ == "__main__":
    main()


# Reflection:
# Prefer a list comprehension when I need to keep and reuse all transformed
# values, such as a list of passing trainees for a later report. Prefer a
# generator expression when I only need one aggregate result, such as sum()
# over thousands of scores, because values are produced one at a time.
