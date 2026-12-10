from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class Trainee:
    id: int
    name: str
    score: int
    joined: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> dict:  # JSON-safe version of a Trainee
        return {'id': self.id, 'name': self.name, 'score': self.score,
                'joined': self.joined.isoformat()}  # datetime -> text
