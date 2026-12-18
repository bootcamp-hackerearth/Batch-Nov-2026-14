from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from enum import Enum
from typing import Optional
from zoneinfo import ZoneInfo

from app.config import Settings


class Shift(str, Enum):
    A = "A"
    B = "B"
    C = "C"


@dataclass(frozen=True)
class ShiftWindow:
    shift: Shift
    shift_date: date             # the date the shift STARTS (shift C ends next day)
    start: datetime
    end: datetime

    @property
    def minutes(self) -> float:
        return (self.end - self.start).total_seconds() / 60

    def overlap_seconds(self, start: datetime, end: datetime) -> float:
        s, e = max(start, self.start), min(end, self.end)
        return max(0.0, (e - s).total_seconds())


class ShiftCalendar:
    """R-02: A 06-14, B 14-22, C 22-06 in plant time."""

    def __init__(self, settings: Optional[Settings] = None):
        s = settings or Settings()
        self.tz = ZoneInfo(s.TIMEZONE)
        self._length = timedelta(hours=s.SHIFT_HOURS)
        self._starts = {
            Shift.A: time.fromisoformat(s.SHIFT_A_START),
            Shift.B: time.fromisoformat(s.SHIFT_B_START),
            Shift.C: time.fromisoformat(s.SHIFT_C_START),
        }

    def window(self, shift_date: date, shift) -> ShiftWindow:
        shift = Shift(shift)
        start = datetime.combine(shift_date, self._starts[shift], tzinfo=self.tz)
        return ShiftWindow(shift, shift_date, start, start + self._length)

    def windows_for(self, shift_date: date) -> list[ShiftWindow]:
        return [self.window(shift_date, sh) for sh in Shift]

    def shift_for(self, ts: datetime) -> ShiftWindow:
        local_date = ts.astimezone(self.tz).date()
        for d in (local_date - timedelta(days=1), local_date):
            for w in self.windows_for(d):
                if w.start <= ts < w.end:
                    return w
        raise ValueError(f"no shift found for {ts}")

    def split(self, start: datetime, end: datetime) -> list[tuple[ShiftWindow, float]]:
        """T-07: split an interval across shifts. Returns [(window, minutes)]."""
        first = start.astimezone(self.tz).date() - timedelta(days=1)
        last = end.astimezone(self.tz).date()
        parts = []
        d = first
        while d <= last:
            for w in self.windows_for(d):
                sec = w.overlap_seconds(start, end)
                if sec > 0:
                    parts.append((w, sec / 60))
            d += timedelta(days=1)
        return sorted(parts, key=lambda p: p[0].start)