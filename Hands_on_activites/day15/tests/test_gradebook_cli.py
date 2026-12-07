from __future__ import annotations

from pathlib import Path
from unittest.mock import Mock, patch

import pytest
import requests

from cli import main
from gradebook import (
    RecordFormatError,
    ScoreRangeError,
    StorageError,
    TraineeRecord,
    compute_grade,
    fetch,
    list_records,
    load,
    load_file,
    parse_line,
    save,
    summarise,
)
from gradebook.services import API_BASE


# --- Parsing & Validation Tests ---


@pytest.mark.parametrize(
    "raw, expected_name, expected_score, expected_grade",
    [
        ("alice: 92", "Alice", 92, "A"),
        ("  BOB : 0 ", "Bob", 0, "F"),
        ("charlie:100", "Charlie", 100, "A"),
        ("diana: 60", "Diana", 60, "D"),
    ],
)
def test_parse_line_valid(
    raw: str, expected_name: str, expected_score: int, expected_grade: str
) -> None:
    rec = parse_line(raw)
    assert rec.name == expected_name
    assert rec.score == expected_score
    assert rec.grade == expected_grade


@pytest.mark.parametrize("bad_input", ["alice-92", ":55", "alice:notanumber", "onlyname"])
def test_parse_line_malformed_raises(bad_input: str) -> None:
    with pytest.raises(RecordFormatError):
        parse_line(bad_input)


def test_score_range_error_payload() -> None:
    with pytest.raises(ScoreRangeError) as exc:
        TraineeRecord("Eve", 150)
    assert exc.value.value == 150


# --- Grading, Reporting & File Loading Tests ---


@pytest.mark.parametrize(
    "score, expected",
    [
        (90, "A"),
        (89, "B"),
        (80, "B"),
        (79, "C"),
        (70, "C"),
        (69, "D"),
        (60, "D"),
        (59, "F"),
    ],
)
def test_compute_grade_boundaries(score: int, expected: str) -> None:
    assert compute_grade(score) == expected


def test_load_file_skips_bad_lines(tmp_path: Path) -> None:
    sample = tmp_path / "trainees.txt"
    sample.write_text("Alice: 92\nbad-line\nBob: 55\nEve: 150\n", encoding="utf-8")

    records, skipped = load_file(sample)

    assert len(records) == 2
    assert skipped == 2


def test_list_records_and_summarise() -> None:
    roster = [
        TraineeRecord("Bob", 55),
        TraineeRecord("Alice", 92),
        TraineeRecord("Charlie", 78),
    ]
    passing_sorted = list_records(roster, passing_only=True)
    assert [r.name for r in passing_sorted] == ["Alice", "Charlie"]
    assert [r.name for r in list_records(roster, sort_by="name")] == ["Alice", "Bob", "Charlie"]

    summary = summarise(roster)
    assert summary == {
        "count": 3,
        "mean": 75.0,
        "min": 55,
        "max": 92,
        "grades": {"A": 1, "C": 1, "F": 1},
    }


# --- JSON Storage Round-Trip & Edge Case Tests ---


def test_storage_save_load_round_trip(tmp_path: Path) -> None:
    state_file = tmp_path / "state.json"
    original = [TraineeRecord("Alice", 92, tags=["python"]), TraineeRecord("Bob", 55)]

    save(original, state_file)
    restored = load(state_file)

    assert restored == original


def test_storage_corrupt_json_raises_storage_error(tmp_path: Path) -> None:
    corrupt = tmp_path / "bad.json"
    corrupt.write_text("{corrupt", encoding="utf-8")

    with pytest.raises(StorageError):
        load(corrupt)


# --- Mocked HTTP Service Tests (Offline) ---


def test_fetch_success() -> None:
    fake_resp = Mock()
    fake_resp.json.return_value = {"id": 3, "name": "Clementine Bauch", "email": "nathan@yesenia.net"}

    with patch("gradebook.services._session.get", return_value=fake_resp) as mock_get:
        result = fetch(3)

    assert result is not None
    assert result["name"] == "Clementine Bauch"
    mock_get.assert_called_once_with(f"{API_BASE}/users/3", timeout=5)


def test_fetch_timeout_returns_none(caplog: pytest.LogCaptureFixture) -> None:
    with patch(
        "gradebook.services._session.get",
        side_effect=requests.exceptions.Timeout("timed out"),
    ):
        assert fetch(3) is None
    assert "timed out" in caplog.text


def test_fetch_connection_error_returns_none(caplog: pytest.LogCaptureFixture) -> None:
    with patch(
        "gradebook.services._session.get",
        side_effect=requests.exceptions.ConnectionError("offline"),
    ):
        assert fetch(3) is None
    assert "unreachable" in caplog.text


def test_fetch_http_404_returns_none(caplog: pytest.LogCaptureFixture) -> None:
    fake_resp = Mock()
    fake_resp.status_code = 404
    fake_resp.raise_for_status.side_effect = requests.exceptions.HTTPError(
        "404", response=fake_resp
    )

    with patch("gradebook.services._session.get", return_value=fake_resp):
        assert fetch(9999) is None
    assert "HTTP status 404" in caplog.text


# --- CLI End-to-End Integration Tests ---


def test_cli_end_to_end_workflow(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    state = str(tmp_path / "cli_state.json")
    input_file = tmp_path / "trainees.txt"
    input_file.write_text("Alice: 92\nBob: 55\n", encoding="utf-8")

    assert main(["--state", state, "load", str(input_file)]) == 0
    assert main(["--state", state, "list", "--passing"]) == 0
    assert "Alice: 92 (A)" in capsys.readouterr().out

    # Deliberate out-of-range failure handled cleanly at CLI boundary
    assert main(["--state", state, "add", "Eve", "150"]) == 1
    assert "error: score must be 0-100, got 150" in capsys.readouterr().err

    assert main(["--state", state, "report"]) == 0


# Reflection (Build Task 4):
# Earlier in the sprint, bundling multiple unrelated edits into a single commit made it harder to isolate why a test
# broke or write a focused commit message. Starting today, I will create one short-lived feature branch per command
# or module (`feat/cli-load`, `feat/cli-fetch`), run `mypy` and `pytest` before each commit, and keep every commit
# scoped to one logical change.