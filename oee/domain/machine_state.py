from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class MachineState(str, Enum):
    RUN = "RUN"
    STOP = "STOP"
    PLANNED_STOP = "PLANNED_STOP"
    OFF = "OFF"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class MachineStateRecord:
    machine_id: str
    ts: datetime                 # timezone-aware (UTC)
    state: MachineState
    total_count: int             # cumulative part counter (can reset)
    reject_count: int = 0        # rejects produced in THIS interval (not cumulative)