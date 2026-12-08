"""Assignment 2: dataclasses, Optional, Union and JSON round-trip."""
from dataclasses import dataclass, field
import json
from toolkit.errors import ScoreRangeError


@dataclass
class TraineeRecord:
    name: str
    score: int
    tags: list[str] = field(default_factory=list)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        if not 0 <= self.score <= 100:
            raise ScoreRangeError(self.score)
        self.grade = "A" if self.score >= 90 else "B" if self.score >= 75 else "C" if self.score >= 60 else "D"

    def to_dict(self) -> dict[str, object]:
        return {"name": self.name, "score": self.score, "tags": self.tags}

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "TraineeRecord":
        raw_tags = data.get("tags", [])
        tags = [str(tag) for tag in raw_tags] if isinstance(raw_tags, list) else []
        return cls(str(data["name"]), int(data["score"]), tags)


@dataclass(order=True)
class Ranked:
    score: int
    name: str


@dataclass(frozen=True)
class Slot:
    day: str
    hour: int


def find(roster: list[TraineeRecord], name: str) -> TraineeRecord | None:
    return next((trainee for trainee in roster if trainee.name == name), None)


def best_by_tag(roster: list[TraineeRecord], tag: str) -> TraineeRecord | None:
    matches = [trainee for trainee in roster if tag in trainee.tags]
    return max(matches, key=lambda trainee: trainee.score, default=None)


def load_score(raw: str) -> int | str:
    try:
        return int(raw)
    except ValueError:
        return f"unparseable score: {raw!r}"


def main() -> None:
    roster = [TraineeRecord("Alice", 92, ["python", "api"]),
              TraineeRecord("Bob", 68, ["python"]),
              TraineeRecord("Chitra", 81, ["testing"])]
    print("REPR:", roster[0])
    print("VALUE EQUALITY:", roster[0] == TraineeRecord("Alice", 92, ["python", "api"]))
    print("RANKED:", sorted([Ranked(68, "Bob"), Ranked(92, "Alice"), Ranked(81, "Chitra")]))
    slot = Slot("Monday", 10)
    print("FROZEN SLOT DICT KEY:", {slot: "classroom"})
    # slot.hour = 11 would raise FrozenInstanceError.
    found = find(roster, "Alice")
    tagged = best_by_tag(roster, "python")
    if found is not None:
        print("FOUND:", found.name, found.score)
    if tagged is not None:
        print("BEST PYTHON TAG:", tagged.name, tagged.score)
    score = load_score("88")
    if isinstance(score, int):
        print("NARROWED UNION:", score + 2)
    else:
        print("UNION ERROR:", score)
    # For exceptional failure paths, Day 12 exceptions are clearer than returning error strings.
    encoded = json.dumps(roster[0].to_dict())
    restored = TraineeRecord.from_dict(json.loads(encoded))
    assert restored == roster[0]
    print("JSON ROUND TRIP:", restored == roster[0])


if __name__ == "__main__":
    main()
