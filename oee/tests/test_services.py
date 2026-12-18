from datetime import date, datetime, timedelta, timezone

import pytest

from crud import AlertRepo, CounterEventRepo, GapRepo, StateRepo, StopRepo
from app.domain.pipeline import UnknownMachineError
from scripts.seed_t01 import build as build_t01
from services.ingest_service import IngestService
from services.oee_service import OeeService
from app.infrastructure.simulator.scenarios import build_records

T0 = datetime(2026, 12, 10, 0, 30, tzinfo=timezone.utc)


def test_gap_and_alert_across_two_batches(app):
    svc = IngestService()
    assert svc.ingest_records(build_records("M1", T0, [("RUN", 60)]))["accepted"] == 60
    r2 = svc.ingest_records(build_records("M1", T0 + timedelta(seconds=660),
                                          [("RUN", 60)], start_count=1))
    assert r2["accepted"] == 60 and r2["gaps_created"] == 1
    gaps = GapRepo().for_machine("M1")
    assert len(gaps) == 1 and (gaps[0].end_ts - gaps[0].start_ts).total_seconds() == 600
    assert len(AlertRepo().find_alerts(type="data_gap")) == 1
    assert StopRepo().find_stops("M1") == []                     # T-03: no stop row


def test_open_stop_continues_across_batches(app):
    svc = IngestService()
    svc.ingest_records(build_records("M1", T0, [("RUN", 60), ("STOP", 200)]))
    assert StopRepo().find_stops("M1")[0].end_ts is None
    svc.ingest_records(build_records("M1", T0 + timedelta(seconds=260),
                                     [("STOP", 100), ("RUN", 10)], start_count=1))
    stops = StopRepo().find_stops("M1")
    assert len(stops) == 1 and stops[0].duration_s == 300 and stops[0].is_minor is False


def test_counter_reset_and_duplicates(app):
    svc = IngestService()
    raw = [{"machine_id": "M1", "ts": f"2026-12-10T00:30:0{i}Z", "state": "RUN", "total_count": c}
           for i, c in enumerate([89999, 90000, 12])]
    assert svc.ingest(raw)["accepted"] == 3
    assert [r.increment for r in StateRepo().between("M1", T0, T0 + timedelta(seconds=10))] == [0, 1, 12]
    assert len(CounterEventRepo().find(machine_id="M1")) == 1     # T-05
    assert svc.ingest(raw)["rejected"] == 3                       # same timestamps again


def test_invalid_records_and_unknown_machine(app):
    svc = IngestService()
    bad = [{"machine_id": "M1", "ts": "bad", "state": "RUN", "total_count": 1},
           {"machine_id": "M1", "ts": "2026-12-10T00:30:00Z", "state": "BOGUS", "total_count": 1}]
    res = svc.ingest(bad)
    assert res["accepted"] == 0 and res["rejected"] == 2
    with pytest.raises(UnknownMachineError):
        svc.ingest([{"machine_id": "M99", "ts": "2026-12-10T00:30:00Z",
                     "state": "RUN", "total_count": 0}])


def test_silent_controller_alert(app):
    svc = IngestService()
    svc.ingest_records(build_records("M1", T0, [("RUN", 60)]))
    last = T0 + timedelta(seconds=59)
    assert svc.check_silence(last + timedelta(minutes=9)) == []
    assert len(svc.check_silence(last + timedelta(minutes=10))) == 1       # T-06
    assert svc.check_silence(last + timedelta(minutes=11)) == []           # no duplicate


def test_t01_oee_from_database(app):
    res = IngestService().ingest_records(build_t01())
    assert res["accepted"] == 28800 and res["gaps_created"] == 0
    r = OeeService().calculate("T01", date(2026, 12, 10), "A")
    assert r.planned_min == pytest.approx(450) and r.run_min == pytest.approx(400)
    assert round(r.availability, 3) == 0.889 and round(r.performance, 3) == 0.900
    assert round(r.quality, 3) == 0.944 and r.oee_pct == 75.6
    rows = OeeService().get_range("T01", date(2026, 12, 10), date(2026, 12, 10))
    assert len(rows) == 1 and rows[0]["oee_pct"] == 75.6