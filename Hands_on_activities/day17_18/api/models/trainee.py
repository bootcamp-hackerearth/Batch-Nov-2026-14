from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Trainee:
    id: int
    name: str
    score: int
    joined: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict[str, Any]:
        return {
            'id': self.id,
            'name': self.name,
            'score': self.score,
            'joined': self.joined.isoformat(),
        }

    @classmethod
    def from_dict(cls, trainee_id: int, data: dict[str, Any]) -> 'Trainee':
        """Stretch (Assignment 2): construct a Trainee from a validated payload."""
        return cls(
            id=trainee_id,
            name=data['name'].strip(),
            score=data['score'],
        )