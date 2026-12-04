
from dataclasses import dataclass
from datetime import datetime

from .config import MACHINE_STATES, MINOR_STOP_SECONDS


@dataclass
class Machine:
    machine_id: str
    line_id: str
    ideal_cycle_s: float

    def __post_init__(self):
        if not self.machine_id.strip():
            raise ValueError("Machine ID cannot be empty.")

        if not self.line_id.strip():
            raise ValueError("Line ID cannot be empty.")

        if self.ideal_cycle_s <= 0:
            raise ValueError("Ideal cycle time must be greater than zero.")


@dataclass
class MachineStateTS:
    machine_id: str
    ts: datetime
    state: str
    total_count: int
    good_count: int = 0

    def __post_init__(self):
        if not self.machine_id.strip():
            raise ValueError("Machine ID cannot be empty.")

        if self.state not in MACHINE_STATES:
            raise ValueError(f"Invalid machine state: {self.state}")

        if self.total_count < 0:
            raise ValueError("Production count cannot be negative.")

        if self.good_count < 0:
            raise ValueError("Good count cannot be negative.")

        if self.good_count > self.total_count:
            raise ValueError("Good count cannot exceed total count.")

        if self.ts.tzinfo is None or self.ts.utcoffset() is None:
            raise ValueError("Timestamp must include timezone information.")


@dataclass
class StopEvent:
    stop_id: int
    machine_id: str
    start_ts: datetime
    end_ts: datetime
    duration_s: int
    is_minor: bool

    def __post_init__(self):
        if self.stop_id <= 0:
            raise ValueError("Stop ID must be greater than zero.")

        if not self.machine_id.strip():
            raise ValueError("Machine ID cannot be empty.")

        if self.start_ts.tzinfo is None or self.end_ts.tzinfo is None:
            raise ValueError("Stop timestamps must include timezone information.")

        if self.end_ts < self.start_ts:
            raise ValueError("Stop end time cannot be earlier than start time.")

        if self.duration_s <= 0:
            raise ValueError("Stop duration must be greater than zero.")

        if self.is_minor != (self.duration_s < MINOR_STOP_SECONDS):
            raise ValueError("Incorrect minor stop classification.")


@dataclass
class DataGap:
    machine_id: str
    start_ts: datetime
    end_ts: datetime
    duration_s: int
    alert: bool = False

    def __post_init__(self):
        if not self.machine_id.strip():
            raise ValueError("Machine ID cannot be empty.")

        if self.start_ts.tzinfo is None or self.end_ts.tzinfo is None:
            raise ValueError("Data gap timestamps must include timezone information.")

        if self.end_ts <= self.start_ts:
            raise ValueError("Data gap end time must be after start time.")

        if self.duration_s <= 0:
            raise ValueError("Data gap duration must be greater than zero.")


@dataclass
class OeeShift:
    machine_id: str
    shift_name: str
    start_ts: datetime
    end_ts: datetime
    planned_production_time: int
    run_time: int
    total_count: int
    good_count: int
    availability: float
    performance: float
    quality: float
    oee: float

    def __post_init__(self):
        if not self.machine_id.strip():
            raise ValueError("Machine ID cannot be empty.")

        if not self.shift_name.strip():
            raise ValueError("Shift name cannot be empty.")

        if self.start_ts.tzinfo is None or self.end_ts.tzinfo is None:
            raise ValueError("Shift timestamps must include timezone information.")

        if self.end_ts <= self.start_ts:
            raise ValueError("Shift end time must be after start time.")

        if self.planned_production_time < 0 or self.run_time < 0:
            raise ValueError("Production times cannot be negative.")

        if self.total_count < 0 or self.good_count < 0:
            raise ValueError("Production counts cannot be negative.")

        if self.good_count > self.total_count:
            raise ValueError("Good count cannot exceed total count.")


@dataclass
class CounterEvent:
    machine_id: str
    ts: datetime
    previous_count: int
    new_count: int
    increment: int

    def __post_init__(self):
        if not self.machine_id.strip():
            raise ValueError("Machine ID cannot be empty.")

        if self.ts.tzinfo is None or self.ts.utcoffset() is None:
            raise ValueError("Counter event timestamp must include timezone information.")

        if self.previous_count < 0 or self.new_count < 0:
            raise ValueError("Counter values cannot be negative.")

        if self.new_count >= self.previous_count:
            raise ValueError("Counter event must represent a counter reset.")

        if self.increment != self.new_count:
            raise ValueError("Counter reset increment must equal the new counter value.")
