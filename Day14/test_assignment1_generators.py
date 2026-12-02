from pathlib import Path
import sys

DAY13_DIR = Path(__file__).resolve().parent.parent / "Day13"
sys.path.insert(0, str(DAY13_DIR))

from assignment1_generators import Roster, flatten, parse, read_lines, top_scorers


def test_roster_iteration() -> None:
    roster = Roster(["Alice", "Bob"])
    assert list(roster) == ["Alice", "Bob"]
    first, second = roster
    assert (first, second) == ("Alice", "Bob")


def test_read_lines_and_parse(tmp_path: Path) -> None:
    path = tmp_path / "scores.txt"
    path.write_text("alice:92\n\nbob:55\n", encoding="utf-8")
    counter = [0]

    records = list(parse(read_lines(path, counter)))

    assert records == [("Alice", 92), ("Bob", 55)]
    assert counter[0] == 2


def test_top_scorers() -> None:
    records = [("Alice", 92), ("Bob", 55), ("Charlie", 75)]
    assert list(top_scorers(records)) == [("Alice", 92), ("Charlie", 75)]


def test_flatten() -> None:
    assert list(flatten([1, 2], [3], [4, 5])) == [1, 2, 3, 4, 5]
