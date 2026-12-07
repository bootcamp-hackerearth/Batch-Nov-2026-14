from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from gradebook.errors import ScoreRangeError

PASS_MARK: int = 60


def compute_grade(score: int) -> str:
    """Return letter grade for a score in 0..100."""
    if not 0 <= score <= 100:
        raise ScoreRangeError(score)
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= PASS_MARK:
        return "D"
    return "F"


@dataclass
class TraineeRecord:

    name: str
    score: int
    tags: list[str] = field(default_factory=list)
    grade: str = field(init=False)

    def __post_init__(self) -> None:
        self.name = self.name.strip().title()
        if not 0 <= self.score <= 100:
            raise ScoreRangeError(self.score)
        self.grade = compute_grade(self.score)

    def __str__(self) -> str:
        return f"{self.name}: {self.score} ({self.grade})"

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "score": self.score,
            "tags": list(self.tags),
            "grade": self.grade,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TraineeRecord:
        return cls(
            name=str(data["name"]),
            score=int(data["score"]),
            tags=list(data.get("tags", [])),
        )