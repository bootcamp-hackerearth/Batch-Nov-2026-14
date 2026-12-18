from datetime import date, datetime, timedelta, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest

from app.domain.classify import InvalidCategoryError, MinorStopError
from app.domain.counters import CountRecord
from app.domain.machine import Machine
from app.domain.machine_state import MachineState, MachineStateRecord
from app.domain.oee import OeeCalculator
from app.domain.pipeline import OeePipeline, UnknownMachineError
from app.domain.shifts import ShiftCalendar
from app.domain.stops import PlannedInterval, StopEvent
from app.infrastructure.simulator.machine_sim import MachineSimulator
from app.infrastructure.simulator.scenarios import build_records

T0 = datetime(2026, 12, 10, 0, 30, tzinfo=timezone.utc)      # 06:00 IST = start of shift A
DAY = date(2026, 12, 10)


@pytest.fixture
def pipe():
    return OeePipeline([Machine("M1", "L1", Decimal("60"))])


def test_t01_oee_example():
    cal = ShiftCalendar()
    w = cal.window(DAY, "A")                                   # 480 min
    planned = [PlannedInterval("M1", w.start, w.start + timedelta(minutes=30))]
    stops = [StopEvent("s1", "M1", w.start + timedelta(minutes=60),
                       w.start + timedelta(minutes=110), 3000, False)]
    counts = [CountRecord("M1", w.start + timedelta(hours=2), 360, 20)]   # total 360, good 340
    r = OeeCalculator().compute("M1", Decimal("60"), w, stops, planned, [], counts)
    assert r.planned_min == pytest.approx(450)
    assert r.run_min == pytest.approx(400)
    assert round(r.availability, 3) == 0.889
    assert round(r.performance, 3) == 0.900
    assert round(r.quality, 3) == 0.944
    assert r.oee_pct == 75.6


def test_t02_minor_stop(pipe):
    pipe.ingest_many(build_records("M1", T0, [("RUN", 60), ("STOP", 120), ("RUN", 60)]))
    stop = pipe.stops.stops[0]
    assert stop.duration_s == 120 and stop.is_minor
    assert pipe.classifier.unclassified(now=T0 + timedelta(hours=1)) == []
    assert pipe.calculate_oee("M1", DAY, "A").availability == pytest.approx(1.0)  # no availability loss
    with pytest.raises(MinorStopError):
        pipe.classifier.classify(stop.stop_id, "equipment", "R1", "op1")


def test_t03_gap_excluded(pipe):
    pipe.ingest_many(build_records("M1", T0, [("RUN", 60)]))
    pipe.ingest_many(build_records("M1", T0 + timedelta(seconds=660), [("RUN", 60)], start_count=1))
    assert len(pipe.gaps.gaps) == 1 and pipe.gaps.gaps[0].duration_s == 600
    assert pipe.stops.stops == []                              # no stop row
    assert len(pipe.gaps.alerts) == 1                          # gap >= 10 min -> alert
    assert pipe.calculate_oee("M1", DAY, "A").planned_min == pytest.approx(2.0)  # 12 min - 10 min gap


def test_t04_classification_deadline(pipe):
    pipe.ingest_many(build_records("M1", T0, [("RUN", 60), ("STOP", 360), ("RUN", 60)]))
    stop = pipe.stops.stops[0]
    assert stop.duration_s == 360 and not stop.is_minor
    assert pipe.classifier.unclassified(now=stop.end_ts + timedelta(minutes=10)) == []
    assert len(pipe.classifier.unclassified(now=stop.end_ts + timedelta(minutes=16))) == 1
    with pytest.raises(InvalidCategoryError):
        pipe.classifier.classify(stop.stop_id, "abc", "R1", "op1")
    pipe.classifier.classify(stop.stop_id, "equipment", "R1", "op1")
    assert pipe.classifier.unclassified(now=stop.end_ts + timedelta(hours=1)) == []


def test_t05_counter_reset(pipe):
    for i, c in enumerate([89999, 90000, 12]):
        pipe.ingest(MachineStateRecord("M1", T0 + timedelta(seconds=i), MachineState.RUN, c))
    assert [c.increment for c in pipe.counts] == [0, 1, 12]
    assert len(pipe.counters.events) == 1


def test_t06_silent_controller(pipe):
    pipe.ingest_many(build_records("M1", T0, [("RUN", 60)]))
    last = T0 + timedelta(seconds=59)
    assert pipe.gaps.check_silence(last + timedelta(minutes=9)) == []
    alerts = pipe.gaps.check_silence(last + timedelta(minutes=10))
    assert len(alerts) == 1 and alerts[0].type == "data_gap"
    assert pipe.gaps.check_silence(last + timedelta(minutes=11)) == []      # no duplicate


def test_t07_shift_boundary():
    cal = ShiftCalendar()
    tz = ZoneInfo("Asia/Kolkata")
    parts = cal.split(datetime(2026, 12, 10, 13, 50, tzinfo=tz),
                      datetime(2026, 12, 10, 14, 10, tzinfo=tz))
    assert [(w.shift.value, round(m, 1)) for w, m in parts] == [("A", 10.0), ("B", 10.0)]


def test_t08_simulator():
    machines = [Machine(f"M{i}", "L1", Decimal("60")) for i in (1, 2, 3)]
    sim = MachineSimulator(machines, hours=1, seed=42, allow_gaps=False)
    records = list(sim.iter_records())
    assert len(records) == 3 * 3600
    for m in machines:
        rows = [r for r in records if r.machine_id == m.machine_id]
        assert len(rows) == 3600
        for prev, cur in zip(rows, rows[1:]):
            assert (cur.ts - prev.ts).total_seconds() == 1
            if cur.total_count > prev.total_count:
                assert cur.state == MachineState.RUN             # counts rise only when RUN
    assert records == list(MachineSimulator(machines, hours=1, seed=42, allow_gaps=False).iter_records())


def test_unknown_machine(pipe):
    with pytest.raises(UnknownMachineError):
        pipe.ingest(MachineStateRecord("M99", T0, MachineState.RUN, 0))

def test_parts_during_gap_not_counted(pipe):
    pipe.ingest_many(build_records("M1", T0, [("RUN", 60)]))                       # count 0 -> 1
    pipe.ingest_many(build_records("M1", T0 + timedelta(seconds=660),
                                   [("RUN", 60)], start_count=11))                 # 11 -> 12
    assert sum(c.increment for c in pipe.counts) == 2      # the jump from 1 to 11 is ignored