from functools import reduce, partial

RAW: list[str] = [' alice : 92', 'BOB:55', 'charlie: 78', 'diana: 92', 'eve: 45']


# --- Task 1: Build a map/filter pipeline ---
def parse(raw: str) -> tuple[str, int]:
    name, score = raw.split(':')
    return name.strip().title(), int(score.strip())


def is_passing(record: tuple[str, int]) -> bool:
    return record[1] >= 60


def pipeline(raw_data: list[str]) -> list[tuple[str, int]]:
    return list(filter(is_passing, map(parse, raw_data)))


# Single list comprehension equivalent:
passing_comp: list[tuple[str, int]] = [
    parsed for row in RAW if (parsed := parse(row))[1] >= 60
]
# Comment: The map/filter pipeline reads very cleanly here because it reuses
# named functions (`parse` and `is_passing`), avoiding the walrus operator (:=)
# needed in a single-pass comprehension to prevent calling parse() twice.


# --- Task 2: Rank with key functions and fold with reduce ---
def leaderboard(records: list[tuple[str, int]]) -> list[tuple[str, int]]:
    return sorted(records, key=lambda t: (-t[1], t[0]))


def top_and_bottom(records: list[tuple[str, int]]) -> tuple[str, str]:
    highest = max(records, key=lambda t: t[1])[0]
    lowest = min(records, key=lambda t: t[1])[0]
    return highest, lowest


# --- Stretch: functools.partial ---
def curve(score: int, bonus: int, cap: int) -> int:
    return min(score + bonus, cap)


curve5 = partial(curve, bonus=5, cap=100)


if __name__ == '__main__':
    print("parse(' alice : 92') ->", parse(' alice : 92'))
    passing_records = pipeline(RAW)
    print("pipeline(RAW) ->", passing_records)
    assert passing_records == passing_comp

    ranked = leaderboard(passing_records)
    print("leaderboard(...) ->", ranked)
    print("top_and_bottom(...) ->", top_and_bottom(ranked))

    # Reduce vs sum
    total_reduce: int = reduce(lambda acc, rec: acc + rec[1], passing_records, 0)
    total_sum: int = sum(score for _, score in passing_records)
    assert total_reduce == total_sum
    print("Total passing score ->", total_reduce)

    # Stretch execution
    scores_only: list[int] = [score for _, score in passing_records]
    curved_scores: list[int] = list(map(curve5, scores_only))
    print("Curved passing scores ->", curved_scores)

