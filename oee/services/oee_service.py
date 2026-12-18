from dataclasses import replace
from datetime import date, timedelta
from typing import Optional

from sqlalchemy import func, or_, select

from app.config import Settings
from crud import OeeRepo
from app.domain.counters import CountRecord
from app.domain.oee import OeeCalculator, OeeShift
from app.domain.pipeline import UnknownMachineError
from app.domain.shifts import Shift, ShiftCalendar
from extensions import db
from models import GapModel, MachineModel, PlannedModel, StateModel, StopModel
from services.mappers import gap_to_domain, planned_to_domain, stop_to_domain


class NoDataError(Exception):
    pass


class OeeService:
    def __init__(self, settings: Optional[Settings] = None):
        self.settings = settings or Settings()
        self.calendar = ShiftCalendar(self.settings)
        self.calculator = OeeCalculator(self.settings)

    def calculate(self, machine_id: str, shift_date: date, shift, partial: bool = True,
                  save: bool = True) -> OeeShift:
        machine = db.session.get(MachineModel, machine_id)
        if machine is None:
            raise UnknownMachineError(machine_id)
        window = self.calendar.window(shift_date, shift)

        first, last, total, rejects = db.session.execute(
            select(func.min(StateModel.ts), func.max(StateModel.ts),
                   func.coalesce(func.sum(StateModel.increment), 0),
                   func.coalesce(func.sum(StateModel.reject_count), 0))
            .where(StateModel.machine_id == machine_id,
                   StateModel.ts >= window.start, StateModel.ts < window.end)).one()
        if first is None:
            raise NoDataError(f"no data for {machine_id} on {shift_date} shift {window.shift.value}")

        if partial:     # only the time we actually have data for
            end = min(window.end, last + timedelta(seconds=self.settings.SAMPLE_INTERVAL_S))
            window = replace(window, start=first, end=end)
        ws, we = window.start, window.end

        stops = db.session.scalars(select(StopModel).where(
            StopModel.machine_id == machine_id, StopModel.start_ts < we,
            or_(StopModel.end_ts.is_(None), StopModel.end_ts > ws))).all()
        planned = db.session.scalars(select(PlannedModel).where(
            PlannedModel.machine_id == machine_id, PlannedModel.start_ts < we,
            or_(PlannedModel.end_ts.is_(None), PlannedModel.end_ts > ws))).all()
        gaps = db.session.scalars(select(GapModel).where(
            GapModel.machine_id == machine_id, GapModel.start_ts < we,
            GapModel.end_ts > ws)).all()

        counts = [CountRecord(machine_id, ws, int(total), int(rejects))]   # sums for the window
        result = self.calculator.compute(
            machine_id, machine.ideal_cycle_s, window,
            [stop_to_domain(s) for s in stops], [planned_to_domain(p) for p in planned],
            [gap_to_domain(g) for g in gaps], counts)
        if save:
            OeeRepo().upsert(result)
        return result

    def calculate_day(self, machine_id: str, shift_date: date, shift: Optional[str] = None,
                      partial: bool = True) -> list[OeeShift]:
        results = []
        for sh in ([shift] if shift else [s.value for s in Shift]):
            try:
                results.append(self.calculate(machine_id, shift_date, sh, partial))
            except NoDataError:
                if shift:
                    raise
        if not results:
            raise NoDataError(f"no data for {machine_id} on {shift_date}")
        return results

    def get_range(self, machine_id: str, start: date, end: date) -> list[dict]:
        if db.session.get(MachineModel, machine_id) is None:
            raise UnknownMachineError(machine_id)
        out = []
        for row in OeeRepo().find_range(machine_id, start, end):
            d = row.to_dict()
            d["oee_pct"] = round(float(row.oee) * 100, 1) if row.oee is not None else None
            out.append(d)
        return out