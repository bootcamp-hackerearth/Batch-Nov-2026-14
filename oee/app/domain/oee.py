from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from app.config import Settings
from app.domain.counters import CountRecord
from app.domain.gaps import DataGap
from app.domain.shifts import ShiftWindow
from app.domain.stops import PlannedInterval, StopEvent


def overlap_seconds(a0: datetime, a1: datetime, b0: datetime, b1: datetime) -> float:
    return max(0.0, (min(a1, b1) - max(a0, b0)).total_seconds())


@dataclass
class OeeShift:
    machine_id: str
    shift_date: date
    shift: str
    planned_min: float
    run_min: float
    total_count: int
    good_count: int
    availability: float
    performance: float
    quality: float
    oee: float

    @property
    def oee_pct(self) -> float:
        """R-03: percentage, one decimal place."""
        return round(self.oee * 100, 1)

    def to_dict(self) -> dict:
        return {
            "machine_id": self.machine_id,
            "shift_date": self.shift_date.isoformat(),
            "shift": self.shift,
            "planned_min": round(self.planned_min, 2),
            "run_min": round(self.run_min, 2),
            "total_count": self.total_count,
            "good_count": self.good_count,
            "availability": round(self.availability, 4),
            "performance": round(self.performance, 4),
            "quality": round(self.quality, 4),
            "oee": round(self.oee, 4),
            "oee_pct": self.oee_pct,
        }


class OeeCalculator:
    """F-03 and TDD section 15."""

    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()

    def compute(self, machine_id: str, ideal_cycle_s: Decimal, window: ShiftWindow,
                stops: list[StopEvent], planned: list[PlannedInterval],
                gaps: list[DataGap], counts: list[CountRecord]) -> OeeShift:
        ws, we = window.start, window.end

        planned_stop_s = sum(
            overlap_seconds(p.start_ts, p.end_ts or we, ws, we)
            for p in planned if p.machine_id == machine_id)

        gap_s = sum(
            overlap_seconds(g.start_ts, g.end_ts, ws, we)
            for g in gaps if g.machine_id == machine_id)

        # Only stops of >= 300 s (full length) reduce availability. Minor stops
        # stay inside run time and show up as a performance loss.
        stop_s = 0.0
        for s in stops:
            if s.machine_id != machine_id:
                continue
            end = s.end_ts or we
            full_s = (end - s.start_ts).total_seconds()
            if full_s >= self.settings.MINOR_STOP_SECONDS:
                stop_s += overlap_seconds(s.start_ts, end, ws, we)   # T-07: clip to window

        planned_production_s = (we - ws).total_seconds() - planned_stop_s - gap_s
        run_s = planned_production_s - stop_s
        planned_min, run_min = planned_production_s / 60, run_s / 60

        in_window = [c for c in counts if c.machine_id == machine_id and ws <= c.ts < we]
        total = sum(c.increment for c in in_window)
        rejects = sum(c.rejects for c in in_window)
        good = max(0, total - rejects)

        availability = run_min / planned_min if planned_min > 0 else 0.0
        performance = (float(ideal_cycle_s) * total / 60) / run_min if run_min > 0 else 0.0
        quality = good / total if total > 0 else 0.0
        oee = availability * performance * quality

        return OeeShift(machine_id, window.shift_date, window.shift.value, planned_min,
                        run_min, total, good, availability, performance, quality, oee)