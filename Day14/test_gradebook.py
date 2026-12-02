from pathlib import Path
import sys

import pytest

DAY13_DIR = Path(__file__).resolve().parent.parent / "Day13"
sys.path.insert(0, str(DAY13_DIR))

from assignment2_dataclasses import ScoreRangeError, TraineeRecord
from gradebook.grading import grade, passing
from gradebook.parsing import PASS_MARK, RecordFormatError, parse_line


@pytest.fixture
def roster() -> list[TraineeRecord]:
    return [
        TraineeRecord("Alice", 92, ["python"]),
        TraineeRecord("Bob", 55, ["sql"]),
    ]


@pytest.fixture
def scores_file(tmp_path: Path) -> Path:
    path = tmp_path / "scores.txt"
    path.write_text("alice:92\nbob:55\n", encoding="utf-8")
    return path


def test_parse_line_valid() -> None:
    # Arrange
    raw = " alice :92"
    # Act
    name, score = parse_line(raw)
    # Assert
    assert name == "Alice"
    assert score == 92


def test_grade_valid_score() -> None:
    # Arrange
    score = 92
    # Act
    result = grade(score)
    # Assert
    assert result == "A"


def test_roster_fixture(roster: list[TraineeRecord]) -> None:
    assert [record.name for record in roster if record.score >= PASS_MARK] == ["Alice"]


def test_scores_file_fixture(scores_file: Path) -> None:
    records = [
        parse_line(line)
        for line in scores_file.read_text(encoding="utf-8").splitlines()
    ]
    assert records == [("Alice", 92), ("Bob", 55)]


def test_passing_records() -> None:
    records = [("Alice", 92), ("Bob", 55)]
    assert passing(records) == [("Alice", 92)]


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("alice:92", ("Alice", 92)),
        (" BOB : 55 ", ("Bob", 55)),
        ("zero:0", ("Zero", 0)),
        ("perfect:100", ("Perfect", 100)),
        ("charlie:75", ("Charlie", 75)),
    ],
)
def test_parse_line_variants(raw: str, expected: tuple[str, int]) -> None:
    assert parse_line(raw) == expected


@pytest.mark.parametrize("raw", ["alice-92", "x:", ":55", "no-colon", "a:b:c"])
def test_bad_records_raise(raw: str) -> None:
    with pytest.raises(RecordFormatError):
        parse_line(raw)


def test_score_range_error_payload() -> None:
    with pytest.raises(ScoreRangeError) as exc:
        TraineeRecord("Eve", 150)
    assert exc.value.value == 150


# pytest -v: 16 passed in 0.08s.
# Deliberately wrong expected value: E AssertionError: assert 'Alice' == 'alice'
# The diff showed - alice / + Alice; the expected value was restored afterwards.
# REFLECTION: I would run pytest, change the grading boundary, and run pytest again.
# The tests show whether the change broke an existing result before review.
