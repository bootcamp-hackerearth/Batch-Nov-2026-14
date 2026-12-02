from dataclasses import dataclass, field
from pathlib import Path
import sys

DAY13_DIR = Path(__file__).resolve().parent.parent / "Day13"
sys.path.insert(0, str(DAY13_DIR))

from gradebook.grading import grade as calculate_grade


class ScoreRangeError(ValueError):
    def __init__(self, value: int) -> None:
        self.value = value
        super().__init__(f"score must be between 0 and 100, got {value}")


@dataclass
class TraineeRecord:
    name: str
    score: int
    tags: list[str] = field(default_factory=list)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        if not 0 <= self.score <= 100:
            raise ScoreRangeError(self.score)
        self.grade = calculate_grade(self.score)


@dataclass(order=True)
class Ranked:
    score: int
    name: str


@dataclass(frozen=True)
class Slot:
    day: str
    hour: int


def find(roster: list[TraineeRecord], name: str) -> TraineeRecord | None:
    for trainee in roster:
        if trainee.name == name:
            return trainee
    return None


def best_by_tag(roster: list[TraineeRecord], tag: str) -> TraineeRecord | None:
    best: TraineeRecord | None = None
    for trainee in roster:
        if tag in trainee.tags and (best is None or trainee.score > best.score):
            best = trainee
    return best


def load_score(raw: str) -> int | str:
    try:
        return int(raw)
    except ValueError:
        return f"unparseable: {raw!r}"


def main() -> None:
    alice = TraineeRecord("Alice", 92, ["python", "sql"])
    bob = TraineeRecord("Bob", 55, ["python"])
    roster = [alice, bob]

    print(alice)
    print(alice == TraineeRecord("Alice", 92, ["python", "sql"]))

    ranked = [Ranked(78, "Charlie"), Ranked(92, "Alice"), Ranked(55, "Bob")]
    print(sorted(ranked))

    slot = Slot("Monday", 10)
    schedule = {slot: "Python class"}
    print(schedule[slot])

    found = find(roster, "Alice")
    tagged = best_by_tag(roster, "python")

    if found is not None:
        print(found.score)
    if tagged is not None:
        print(tagged.score)

    result = load_score("92")
    if isinstance(result, int):
        print(result + 1)
    else:
        print(result)


if __name__ == "__main__":
    main()


# REFLECTION: Writing the dunder methods first showed what a data class does.
# Using @dataclass afterwards removes repeated code while keeping the same behaviour.
# This made it easier to understand and trust the generated methods.