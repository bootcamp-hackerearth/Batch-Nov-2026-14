import itertools
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class CounterEvent:
    id: int
    machine_id: str
    ts: datetime
    event: str = "counter_reset"


@dataclass
class CountRecord:
    """Parts produced in one interval, after counter-reset handling."""
    machine_id: str
    ts: datetime
    increment: int
    rejects: int = 0


class CounterTracker:
    """F-06 / R-06: a decreasing counter is a reset; the increment is the new value."""

    def __init__(self):
        self.last: dict[str, int] = {}
        self.events: list[CounterEvent] = []
        self._ids = itertools.count(1)

    def increment(self, machine_id: str, ts: datetime, new_count: int,
                  after_gap: bool = False) -> int:
        prev = self.last.get(machine_id)
        self.last[machine_id] = new_count
        if prev is None:
            return 0                                   # first reading = baseline
        if new_count < prev:
            self.events.append(CounterEvent(next(self._ids), machine_id, ts))
            return 0 if after_gap else new_count       # never negative
        return 0 if after_gap else new_count - prev 
    
    def resume(self, machine_id: str, last_count: Optional[int]) -> None:
        if last_count is not None:
            self.last[machine_id] = last_count   # parts made during a gap are not counted