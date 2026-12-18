import uuid
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

from app.config import Settings
from app.domain.machine_state import MachineState, MachineStateRecord

# States excluded from planned production time (OFF is treated like a planned stop).
_PLANNED_STATES = (MachineState.PLANNED_STOP, MachineState.OFF)


@dataclass
class StopEvent:
    stop_id: str
    machine_id: str
    start_ts: datetime
    end_ts: Optional[datetime] = None
    duration_s: Optional[int] = None
    is_minor: Optional[bool] = None
    category: Optional[str] = None
    reason_code: Optional[str] = None
    classified_by: Optional[str] = None

    @property
    def is_open(self) -> bool:
        return self.end_ts is None


@dataclass
class PlannedInterval:
    machine_id: str
    start_ts: datetime
    end_ts: Optional[datetime] = None


class StopDetector:
    """F-02 / R-01. Opens a StopEvent on STOP and closes it on the next non-STOP state."""

    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()
        self.stops: list[StopEvent] = []             # all stops, open and closed
        self.planned: list[PlannedInterval] = []     # planned-stop / off intervals
        self._open_stop: dict[str, StopEvent] = {}
        self._open_planned: dict[str, PlannedInterval] = {}

    def process(self, rec: MachineStateRecord) -> Optional[StopEvent]:
        """Returns the StopEvent that this record closed, if any."""
        mid = rec.machine_id
        closed = None

        if rec.state == MachineState.STOP:
            if mid not in self._open_stop:
                ev = StopEvent(str(uuid.uuid4()), mid, rec.ts)
                self._open_stop[mid] = ev
                self.stops.append(ev)
        else:
            closed = self._close_stop(mid, rec.ts)

        if rec.state in _PLANNED_STATES:
            if mid not in self._open_planned:
                iv = PlannedInterval(mid, rec.ts)
                self._open_planned[mid] = iv
                self.planned.append(iv)
        else:
            self._close_planned(mid, rec.ts)

        return closed

    def close_open(self, machine_id: str, at: datetime) -> None:
        """Called when a data gap starts: stop the clock at the last known time."""
        self._close_stop(machine_id, at)
        self._close_planned(machine_id, at)

    def _close_stop(self, machine_id: str, at: datetime) -> Optional[StopEvent]:
        ev = self._open_stop.pop(machine_id, None)
        if ev is None:
            return None
        ev.end_ts = at
        ev.duration_s = int((at - ev.start_ts).total_seconds())
        ev.is_minor = ev.duration_s < self.settings.MINOR_STOP_SECONDS
        return ev

    def _close_planned(self, machine_id: str, at: datetime) -> None:
        iv = self._open_planned.pop(machine_id, None)
        if iv is not None:
            iv.end_ts = at

    def resume(self, open_stop: Optional[StopEvent],
               open_planned: Optional[PlannedInterval]) -> None:
        """Continue a stop / planned interval that was still open in the database."""
        if open_stop is not None:
            self._open_stop[open_stop.machine_id] = open_stop
            self.stops.append(open_stop)
        if open_planned is not None:
            self._open_planned[open_planned.machine_id] = open_planned
            self.planned.append(open_planned)