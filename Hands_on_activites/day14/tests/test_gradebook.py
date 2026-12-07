import pytest
from toolkit.gradebook import parse_line, grade
from toolkit.errors import RecordFormatError, ScoreRangeError
from day14.assignment2_dataclasses import TraineeRecord


@pytest.fixture
def roster():
    return [TraineeRecord("Alice", 92, ["python"]), TraineeRecord("Bob", 55, ["testing"])]


@pytest.fixture
def scores_file(tmp_path):
    file_path = tmp_path / "scores.txt"
    file_path.write_text("alice:92\nbob:55\n", encoding="utf-8")
    return file_path


def test_parse_line_valid():
    # Arrange
    raw = "  alice : 92 "
    # Act
    result = parse_line(raw)
    # Assert
    assert result == ("Alice", 92)


def test_grade_a_boundary():
    # Arrange
    score = 90
    # Act
    result = grade(score)
    # Assert
    assert result == "A"


def test_roster_fixture(roster):
    assert [person.name for person in roster] == ["Alice", "Bob"]


def test_scores_file_fixture(scores_file):
    assert scores_file.read_text(encoding="utf-8").splitlines() == ["alice:92", "bob:55"]


@pytest.mark.parametrize("raw, expected", [
    ("alice:92", ("Alice", 92)),
    ("  BOB : 55 ", ("Bob", 55)),
    ("charlie:100", ("Charlie", 100)),
    ("dina:0", ("Dina", 0)),
    ("eve:75", ("Eve", 75)),
])
def test_parse_line_variants(raw, expected):
    assert parse_line(raw) == expected


@pytest.mark.parametrize("raw", ["alice-92", "x:", ":55", "no-colon", "sam:abc"])
def test_malformed_lines_raise(raw):
    with pytest.raises(RecordFormatError):
        parse_line(raw)


def test_score_range_exception_payload():
    with pytest.raises(ScoreRangeError) as exc:
        TraineeRecord("Eve", 150)
    assert exc.value.value == 150


def test_grade_low_boundary():
    assert grade(0) == "D"


def test_parse_score_out_of_range():
    with pytest.raises(ScoreRangeError) as exc:
        parse_line("alice:101")
    assert exc.value.value == 101


def test_grade_b_and_c_boundaries():
    assert grade(75) == "B"
    assert grade(60) == "C"


def test_grade_out_of_range():
    with pytest.raises(ScoreRangeError):
        grade(101)
