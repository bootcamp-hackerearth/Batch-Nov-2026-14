from __future__ import annotations

PASS_MARK: int = 60


def parse_line(raw: str) -> tuple[str, int]:
    """Validate and parse a 'name:score' string into (Name, score)."""
    if ":" not in raw:
        raise ValueError(f"Invalid record format (missing ':'): {raw!r}")

    name_part, score_part = raw.split(":", maxsplit=1)
    name = name_part.strip().title()
    if not name:
        raise ValueError(f"Empty student name in record: {raw!r}")

    try:
        score = int(score_part.strip())
    except ValueError as exc:
        raise ValueError(f"Non-integer score in record: {raw!r}") from exc

    if not (0 <= score <= 100):
        raise ValueError(f"Score out of range (0-100): {score}")

    return name, score


# Proof of __main__ guard:
# 1. Running `python -m gradebook.parsing` sets __name__ == "__main__", so the demo prints: ('Demo', 75)
# 2. Importing `from gradebook.parsing import parse_line` sets __name__ == "gradebook.parsing", so the demo stays silent.
if __name__ == "__main__":
    print(parse_line("demo:75"))