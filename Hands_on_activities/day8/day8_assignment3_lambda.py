"""
Assignment 3 — Lambda Expressions
UST ELEVATE · Pre-Onboarding Python Full-Stack Program
Day 8 · Sprint 1, Week 2
"""
from collections.abc import Callable

STUDENTS: list[dict] = [
    {'name': 'Alice',   'grade': 'A', 'score': 92, 'city': 'Chennai'},
    {'name': 'Bob',     'grade': 'C', 'score': 55, 'city': 'Mumbai'},
    {'name': 'Charlie', 'grade': 'B', 'score': 78, 'city': 'Chennai'},
    {'name': 'Diana',   'grade': 'A', 'score': 88, 'city': 'Bangalore'},
    {'name': 'Eve',     'grade': 'D', 'score': 42, 'city': 'Mumbai'},
    {'name': 'Frank',   'grade': 'B', 'score': 85, 'city': 'Chennai'},
]


# ★ Stretch — defined first so it can be used throughout main()
def leaderboard(
    students: list[dict],
    *,
    key_func: Callable,
    reverse: bool = False,
) -> list[dict]:
    """Return a sorted copy of students without modifying the original list.

    Abstracts the sort operation so the caller only supplies the lambda.
    sorted() is written exactly once inside this helper.

    Args:
        students: List of student dicts to rank.
        key_func: Keyword-only. Callable used as the sort key.
        reverse: Keyword-only. True for descending order. Defaults to False.

    Returns:
        A new list of student dicts in the requested order.
    """
    return sorted(students, key=key_func, reverse=reverse)


def main() -> None:
    """Run all Assignment 3 demonstrations."""

    # ── Task 1 ────────────────────────────────────────────────────────────────

    # 1. Sort STUDENTS by score descending
    print('=== 1. Sorted by score descending ===')
    by_score_desc = sorted(STUDENTS, key=lambda s: s['score'], reverse=True)
    for s in by_score_desc:
        print(f"  {s['name']}: {s['score']}")

    # 2. Sort by city ascending, then by score descending within each city.
    # Trick: return a tuple (city, -score). Tuples compare element by element,
    # so city sorts ascending; negating score flips its direction to descending.
    print('\n=== 2. City asc, score desc within city ===')
    by_city_score = sorted(
        STUDENTS,
        key=lambda s: (s['city'], -s['score']),
    )
    for s in by_city_score:
        print(f"  {s['city']:<12} {s['name']:<10} {s['score']}")

    # 3. Highest and lowest by score
    print('\n=== 3. Highest and lowest score ===')
    top    = max(STUDENTS, key=lambda s: s['score'])
    bottom = min(STUDENTS, key=lambda s: s['score'])
    print(f"  Highest: {top['name']} ({top['score']})")
    print(f"  Lowest:  {bottom['name']} ({bottom['score']})")

    # 4. Filter to grade A or B using filter() + lambda
    print('\n=== 4. Grade A or B only ===')
    high_grade: list[dict] = list(
        filter(lambda s: s['grade'] in ('A', 'B'), STUDENTS)
    )
    for s in high_grade:
        print(f"  {s['name']}: grade {s['grade']}")

    # 5. map() one-liner: 'Alice: 92 (A)', sorted by name
    # sorted() first (returns a list), then map() formats each record.
    print('\n=== 5. Formatted lines (sorted by name) ===')
    formatted: list[str] = list(map(
        lambda s: f"{s['name']}: {s['score']} ({s['grade']})",
        sorted(STUDENTS, key=lambda s: s['name']),
    ))
    for line in formatted:
        print(f'  {line}')

    # ── Stretch: leaderboard called three ways ─────────────────────────────────
    print('\n=== Stretch: leaderboard ===')

    print('  By score descending:')
    for s in leaderboard(STUDENTS, key_func=lambda s: s['score'], reverse=True):
        print(f"    {s['name']}: {s['score']}")

    print('  By name ascending:')
    for s in leaderboard(STUDENTS, key_func=lambda s: s['name']):
        print(f"    {s['name']}")

    print('  By city ascending:')
    for s in leaderboard(STUDENTS, key_func=lambda s: s['city']):
        print(f"    {s['city']}: {s['name']}")

    # Confirm original list is unchanged (sorted() never modifies in place)
    print(f'\n  STUDENTS[0] still: {STUDENTS[0]["name"]}')   # Alice


# REFLECTION: sorted() vs .sort()
#
#   sorted(iterable, key=...)   returns a NEW list.  Original is unchanged.
#   list.sort(key=...)          sorts IN PLACE and returns None.
#
#   When you still need the original order after sorting, always use sorted().
#   list.sort() is slightly faster (no copy) but destroys the original order.
#   In production: prefer sorted() for safety; use list.sort() only when
#   you explicitly want to mutate the list and no longer need the old order.


if __name__ == '__main__':
    main()
