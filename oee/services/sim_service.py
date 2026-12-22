import math
from datetime import datetime
from typing import Optional

from sqlalchemy import delete

from crud import MachineRepo
from domain.machine import Machine
from domain.pipeline import UnknownMachineError
from extensions import db
from models import (AlertModel, CounterEventModel, GapModel, OeeShiftModel, PlannedModel,
                    StateModel, StatusModel, StopModel)
from services.ingest_service import IngestService
from simulator.simulator import MachineSimulator

SIM_MACHINES = ("M1", "M2", "M3")


def run_simulation(hours: float = 1.0, seed: int = 42, blackout_machine: Optional[str] = None,
                   blackout_minutes: int = 0, allow_gaps: bool = True,
                   start: Optional[datetime] = None) -> dict:
    if not isinstance(hours, (int, float)) or not math.isfinite(hours) or hours <= 0:
        raise ValueError("hours must be a positive number")
    if blackout_minutes < 0:
        raise ValueError("blackout minutes must be non-negative")
    machines = [Machine(m.machine_id, m.line_id, m.ideal_cycle_s)
                for m in sorted(MachineRepo().find(), key=lambda m: m.machine_id)
                if m.machine_id in SIM_MACHINES]
    if not machines:
        raise UnknownMachineError("M1, M2, M3 are not seeded (run python -m scripts.init_db)")
    blackouts = {}
    if blackout_machine and blackout_minutes > 0:
        blackouts[blackout_machine] = (600, blackout_minutes * 60)    # starts at minute 10
    sim = MachineSimulator(machines, start=start, hours=hours, seed=seed,
                           allow_gaps=allow_gaps, blackouts=blackouts)
    result = IngestService().ingest_records(list(sim.iter_records()))
    result.update(machines=[m.machine_id for m in machines], hours=hours, seed=seed,
                  start=sim.start.isoformat().replace("+00:00", "Z"))
    return result


def reset_data() -> None:
    """Deletes all readings, stops, gaps, alerts and OEE rows. Machines are kept."""
    for model in (OeeShiftModel, AlertModel, CounterEventModel, GapModel, PlannedModel,
                  StopModel, StateModel, StatusModel):
        db.session.execute(delete(model))
    db.session.commit()