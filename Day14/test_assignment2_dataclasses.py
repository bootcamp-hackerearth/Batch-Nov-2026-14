import pytest

from assignment2_dataclasses import (
    Ranked,
    ScoreRangeError,
    Slot,
    TraineeRecord,
    best_by_tag,
    find,
    load_score,
)


def test_trainee_record_and_grade() -> None:
    alice = TraineeRecord("Alice", 92)
    assert repr(alice) == "TraineeRecord(name='Alice', score=92, tags=[], grade='A')"
    assert alice == TraineeRecord("Alice", 92)


def test_mutable_default_is_separate() -> None:
    alice = TraineeRecord("Alice", 92)
    bob = TraineeRecord("Bob", 80)
    alice.tags.append("python")
    assert bob.tags == []


def test_score_range_error_payload() -> None:
    with pytest.raises(ScoreRangeError) as exc:
        TraineeRecord("Eve", 150)
    assert exc.value.value == 150


def test_find_and_best_by_tag() -> None:
    roster = [
        TraineeRecord("Alice", 92, ["python"]),
        TraineeRecord("Bob", 85, ["python", "sql"]),
    ]
    assert find(roster, "Alice") == roster[0]
    assert find(roster, "Nobody") is None
    assert best_by_tag(roster, "python") == roster[0]
    assert best_by_tag(roster, "java") is None


def test_union_result() -> None:
    number = load_score("92")
    message = load_score("abc")
    assert isinstance(number, int) and number == 92
    assert isinstance(message, str)


def test_ranked_and_frozen_slot() -> None:
    ranked = [Ranked(80, "Bob"), Ranked(90, "Alice")]
    assert sorted(ranked) == [Ranked(80, "Bob"), Ranked(90, "Alice")]
    slots = {Slot("Monday", 10): "Python class"}
    assert slots[Slot("Monday", 10)] == "Python class"
