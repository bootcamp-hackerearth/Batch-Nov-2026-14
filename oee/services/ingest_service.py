from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import insert, select

from app.config import Settings
from crud import MachineRepo
from app.domain.counters import CounterTracker
from app.domain.gaps import GapDetector
from app.domain.machine_state import MachineState, MachineStateRecord
from app.domain.pipeline import UnknownMachineError
from app.domain.stops import StopDetector
from extensions import db
from models import (AlertModel, CounterEventModel, GapModel, PlannedModel, StateModel,
                    StatusModel, StopModel)
from services.mappers import planned_to_domain, stop_to_domain

_VALID_STATES = {s.value for s in MachineState}


def _is_count(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool) and v >= 0


def parse_record(raw) -> tuple[Optional[MachineStateRecord], Optional[str]]:
    """Validates one JSON record. Returns (record, None) or (None, error message)."""
    if not isinstance(raw, dict):
        return None, "record must be a JSON object"
    try:
        mid = raw["machine_id"]
        if not isinstance(mid, str) or not mid:
            return None, "machine_id must be a non-empty string"
        state = raw["state"]
        if state not in _VALID_STATES:
            return None, f"invalid state {state!r}"
        ts = datetime.fromisoformat(str(raw["ts"]).replace("Z", "+00:00"))
        ts = ts.replace(tzinfo=timezone.utc) if ts.tzinfo is None else ts.astimezone(timezone.utc)
        total, reject = raw["total_count"], raw.get("reject_count", 0)
        if not _is_count(total) or not _is_count(reject):
            return None, "total_count and reject_count must be non-negative integers"
        return MachineStateRecord(mid, ts, MachineState(state), total, reject), None
    except KeyError as exc:
        return None, f"missing field {exc.args[0]}"
    except (ValueError, TypeError) as exc:
        return None, f"invalid value: {exc}"


class IngestService:
    """F-01, F-02, F-05, F-06 on top of MySQL. One request = one transaction."""

    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()

    # ---- entry point for the API (raw JSON dicts) ------------------------
    def ingest(self, raw_records: list) -> dict:
        known = {m.machine_id for m in MachineRepo().find()}
        parsed, errors, unknown = [], [], set()
        for i, raw in enumerate(raw_records):
            rec, err = parse_record(raw)
            if rec is None:
                errors.append({"index": i, "error": err})
            elif rec.machine_id not in known:
                unknown.add(rec.machine_id)
            else:
                parsed.append(rec)
        if unknown:                                   # API: 422, nothing is written
            raise UnknownMachineError(", ".join(sorted(unknown)))
        result = self.ingest_records(parsed)
        result["rejected"] += len(errors)
        result["errors"] = errors[:20]
        return result

    # ---- entry point for the simulator (already-typed records) ----------
    def ingest_records(self, records: list[MachineStateRecord]) -> dict:
        by_machine: dict[str, list] = {}
        for rec in sorted(records, key=lambda r: r.ts):
            by_machine.setdefault(rec.machine_id, []).append(rec)

        totals = {"accepted": 0, "rejected": 0, "gaps_created": 0, "alerts_raised": 0,
                  "counter_resets": 0, "quality_warnings": 0}
        try:
            for mid, recs in by_machine.items():
                for key, value in self._process_machine(mid, recs).items():
                    totals[key] += value
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return totals

    # ---- per machine -----------------------------------------------------
    def _process_machine(self, mid: str, recs: list[MachineStateRecord]) -> dict:
        s = self.settings
        status = db.session.get(StatusModel, mid)
        if status is None:
            status = StatusModel(machine_id=mid, silence_alerted=False)
            db.session.add(status)

        # Rebuild the domain objects from what MySQL remembers.
        counters = CounterTracker()
        counters.resume(mid, status.last_count)
        gaps = GapDetector(s)
        gaps.resume(mid, status.last_ts, bool(status.silence_alerted))
        stops = StopDetector(s)
        open_stop = db.session.scalars(
            select(StopModel).where(StopModel.machine_id == mid, StopModel.end_ts.is_(None))
            .order_by(StopModel.start_ts.desc())).first()
        open_planned = db.session.scalars(
            select(PlannedModel).where(PlannedModel.machine_id == mid, PlannedModel.end_ts.is_(None))
            .order_by(PlannedModel.start_ts.desc())).first()
        stops.resume(stop_to_domain(open_stop) if open_stop else None,
                     planned_to_domain(open_planned) if open_planned else None)

        # Same rules as the in-memory OeePipeline.ingest().
        rows, accepted, rejected = [], 0, 0
        for rec in recs:
            last = gaps.last_seen.get(mid)
            if last is not None and rec.ts <= last:        # duplicate or out of order
                rejected += 1
                continue
            gap = gaps.process(rec)
            if gap is not None:
                stops.close_open(mid, gap.start_ts)
            inc = counters.increment(mid, rec.ts, rec.total_count, after_gap=gap is not None)
            stops.process(rec)
            rows.append({"machine_id": mid, "ts": rec.ts, "state": rec.state.value,
                         "total_count": rec.total_count, "reject_count": rec.reject_count,
                         "increment": inc})
            accepted += 1

        # Save everything (committed by the caller).
        if rows:
            db.session.execute(insert(StateModel), rows)
        for ev in stops.stops:
            db.session.merge(StopModel(
                stop_id=ev.stop_id, machine_id=ev.machine_id, start_ts=ev.start_ts,
                end_ts=ev.end_ts, duration_s=ev.duration_s, is_minor=ev.is_minor,
                category=ev.category, reason_code=ev.reason_code, classified_by=ev.classified_by))
        for p in stops.planned:
            self._save_planned(p)
        for g in gaps.gaps:
            db.session.add(GapModel(gap_id=g.gap_id, machine_id=g.machine_id,
                                    start_ts=g.start_ts, end_ts=g.end_ts, status=g.status))
        for a in gaps.alerts:
            db.session.add(AlertModel(type=a.type, machine_id=a.machine_id,
                                      raised_at=a.raised_at, gap_minutes=round(a.gap_minutes, 2)))
        for e in counters.events:
            db.session.add(CounterEventModel(machine_id=e.machine_id, ts=e.ts, event=e.event))

        if accepted:
            status.first_ts = status.first_ts or rows[0]["ts"]
            status.last_ts = gaps.last_seen[mid]
            status.last_state = rows[-1]["state"]
            status.last_count = counters.last[mid]
            status.silence_alerted = False

        return {"accepted": accepted, "rejected": rejected, "gaps_created": len(gaps.gaps),
                "alerts_raised": len(gaps.alerts), "counter_resets": len(counters.events),
                "quality_warnings": len(gaps.warnings)}

    @staticmethod
    def _save_planned(p) -> None:
        row = db.session.scalars(
            select(PlannedModel).where(PlannedModel.machine_id == p.machine_id,
                                       PlannedModel.start_ts == p.start_ts)).first()
        if row is None:
            db.session.add(PlannedModel(machine_id=p.machine_id, start_ts=p.start_ts,
                                        end_ts=p.end_ts))
        else:
            row.end_ts = p.end_ts

    # ---- T-06: silent controller ----------------------------------------
    def check_silence(self, now: Optional[datetime] = None) -> list[dict]:
        now = now or datetime.now(timezone.utc)
        detector = GapDetector(self.settings)
        statuses = {st.machine_id: st for st in db.session.scalars(
            select(StatusModel).where(StatusModel.last_ts.is_not(None))).all()}
        for mid, st in statuses.items():
            detector.resume(mid, st.last_ts, bool(st.silence_alerted))

        raised = []
        for a in detector.check_silence(now):
            row = AlertModel(type=a.type, machine_id=a.machine_id, raised_at=a.raised_at,
                             gap_minutes=round(a.gap_minutes, 2))
            db.session.add(row)
            statuses[a.machine_id].silence_alerted = True
            raised.append(row)
        db.session.commit()
        return [r.to_dict() for r in raised]