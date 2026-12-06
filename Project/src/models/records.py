from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class MachineStateTS:
    machine_id: str
    ts: datetime
    state: str
    total_count: int


@dataclass
class StopEvent:
    stop_id: str
    machine_id: str
    start_ts: datetime
    end_ts: Optional[datetime]
    duration_s: float
    is_minor: bool
    category: Optional[str] = None
    reason_code: Optional[str] = None
    classified_by: Optional[str] = None


@dataclass
class DataGap:
    gap_id: str
    machine_id: str
    start_ts: datetime
    end_ts: datetime
    status: str = "unknown"


@dataclass
class OEEShift:
    machine_id: str
    shift_date: str
    shift: str
    planned_min: float
    run_min: float
    total_count: int
    good_count: int
    availability: float
    performance: float
    quality: float
    oee: float


@dataclass
class CounterEvent:
    id: str
    machine_id: str
    ts: datetime
    event: str
