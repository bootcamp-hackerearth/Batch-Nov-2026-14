RAW: list[str] = [' alice : 92', 'BOB:55', 'charlie: 78', 'diana: 92', 'eve: 45']


# --- Task 1: Annotate the unannotated ---
def average(scores: list[int]) -> float:
    # Return hint `float`: standard division `/` always produces a float in Python.
    return sum(scores) / len(scores)


def tally(grades: list[str]) -> dict[str, int]:
    # Return hint `dict[str, int]`: maps each grade string key to its integer frequency count.
    counts: dict[str, int] = {}
    for g in grades:
        counts[g] = counts.get(g, 0) + 1
    return counts


def parse(raw: str) -> tuple[str, int]:
    # Return hint `tuple[str, int]`: returns a fixed 2-element pair of cleaned name and integer score.
    name, score = raw.split(':')
    return name.strip().title(), int(score.strip())


def unique_cities(trainees: list[dict[str, str]]) -> set[str]:
    # Return hint `set[str]`: deduplicates city string values extracted from trainee dictionaries.
    return {t['city'] for t in trainees if 'city' in t}


def log(message: str) -> None:
    # Return hint `None`: function performs a print side effect and returns no value.
    print(f'[LOG] {message}')


# --- Task 2: Typed pipeline, end to end ---
def from_rows(rows: list[str]) -> list[tuple[str, int]]:
    return [parse(row) for row in rows]


def summarise(records: list[tuple[str, int]]) -> dict[str, float]:
    scores = [score for _, score in records]
    return {
        'count': float(len(scores)),
        'mean': average(scores),
        'best': float(max(scores)),
    }


if __name__ == '__main__':
    parsed_records = from_rows(RAW)
    print('summarise(from_rows(RAW)) ->', summarise(parsed_records))

    # Deliberate wrong-type call:
    # Editor warning BEFORE running:
    # Argument of type "Literal['oops']" cannot be assigned to parameter "records"
    # of type "list[tuple[str, int]]" in function "summarise"
    #
    # What Python actually does at runtime:
    # Python ignores type hints at runtime and executes `summarise('oops')`, iterating
    # over the string characters ('o', 'o', 'p', 's') until unpacking `for _, score in records`
    # crashes with `ValueError: not enough values to unpack (expected 2, got 1)`.
    try:
        summarise('oops')  # type: ignore[arg-type]
    except ValueError as e:
        print('Runtime crash on summarise("oops"):', e)

