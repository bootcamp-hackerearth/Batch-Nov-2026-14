from dataclasses import replace
from datetime import date, datetime, timedelta
from typing import Iterable, Optional

from app.config import Settings
from app.domain.classify import StopClassifier
from app.domain.counters import CountRecord, CounterTracker
from app.domain.gaps import GapDetector
from app.domain.machine import Machine
from app.domain.machine_state import MachineStateRecord
from app.domain.oee import OeeCalculator, OeeShift
from app.domain.shifts import ShiftCalendar
from app.domain.stops import StopDetector


class UnknownMachineError(Exception):     # API: 422 on ingest, 404 on read
    pass


class OeePipeline:
    """Ties the domain classes together. In the DB phase, the lists become tables."""

    def __init__(self, machines: list[Machine], settings: Optional[Settings] = None):
        self.settings = settings or Settings()
        self.machines = {m.machine_id: m for m in machines}
        self.counters = CounterTracker()
        self.stops = StopDetector(self.settings)
        self.gaps = GapDetector(self.settings)
        self.calendar = ShiftCalendar(self.settings)
        self.calculator = OeeCalculator(self.settings)
        self.classifier = StopClassifier(self.stops.stops, self.settings)
        self.records: list[MachineStateRecord] = []
        self.counts: list[CountRecord] = []
        self.first_seen: dict[str, datetime] = {}

    def ingest(self, rec: MachineStateRecord) -> bool:
        """Returns False for duplicate or out-of-order records (rejected)."""
        if rec.machine_id not in self.machines:
            raise UnknownMachineError(rec.machine_id)
        last = self.gaps.last_seen.get(rec.machine_id)
        if last is not None and rec.ts <= last:
            return False

        gap = self.gaps.process(rec)
        if gap is not None:
            self.stops.close_open(rec.machine_id, gap.start_ts)   # gap time is unknown time

        inc = self.counters.increment(rec.machine_id, rec.ts, rec.total_count,after_gap=gap is not None)
        self.counts.append(CountRecord(rec.machine_id, rec.ts, inc, rec.reject_count))
        self.stops.process(rec)
        self.first_seen.setdefault(rec.machine_id, rec.ts)
        self.records.append(rec)
        return True

    def ingest_many(self, records: Iterable[MachineStateRecord]) -> tuple[int, int]:
        accepted = rejected = 0
        for r in records:
            if self.ingest(r):
                accepted += 1
            else:
                rejected += 1
        return accepted, rejected

    def calculate_oee(self, machine_id: str, shift_date: date, shift,
                      partial: bool = True) -> OeeShift:
        """partial=True limits the window to the time we actually have data for,
        so a 1-hour simulation is not diluted by the other 7 hours of the shift."""
        machine = self.machines.get(machine_id)
        if machine is None:
            raise UnknownMachineError(machine_id)
        window = self.calendar.window(shift_date, shift)
        if partial and machine_id in self.first_seen:
            end = self.gaps.last_seen[machine_id] + timedelta(seconds=self.settings.SAMPLE_INTERVAL_S)
            window = replace(window, start=max(window.start, self.first_seen[machine_id]),
                             end=min(window.end, end))
        return self.calculator.compute(machine_id, machine.ideal_cycle_s, window,
                                       self.stops.stops, self.stops.planned,
                                       self.gaps.gaps, self.counts)