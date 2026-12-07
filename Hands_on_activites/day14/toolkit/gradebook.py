from toolkit.errors import RecordFormatError, ScoreRangeError


def parse_line(raw: str) -> tuple[str, int]:
    """Parse a name:score line and normalize the trainee name."""
    if ":" not in raw:
        raise RecordFormatError(f"missing ':' in {raw!r}")
    name_part, score_part = raw.split(":", 1)
    name = name_part.strip().title()
    score_text = score_part.strip()
    if not name or not score_text:
        raise RecordFormatError(f"missing name or score in {raw!r}")
    try:
        score = int(score_text)
    except ValueError as exc:
        raise RecordFormatError(f"score is not an integer: {score_text!r}") from exc
    if not 0 <= score <= 100:
        raise ScoreRangeError(score)
    return name, score


def grade(score: int) -> str:
    if not 0 <= score <= 100:
        raise ScoreRangeError(score)
    if score >= 90:
        return "A"
    if score >= 75:
        return "B"
    if score >= 60:
        return "C"
    return "D"
