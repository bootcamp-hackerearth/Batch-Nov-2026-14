from dataclasses import dataclass
from typing import Optional


@dataclass
class MachineReading:
    """One reading received from a machine."""
    machine_id: str
    elapsed_second: int
    state: str
    timestamp: str
    total_count: int

    @classmethod
    def from_dict(cls, row):
        return cls(
            machine_id=row["machine_id"],
            elapsed_second=int(row["elapsed_second"]),
            state=row["state"],
            timestamp=row["timestamp"],
            total_count=int(row["total_count"]),
        )


@dataclass
class OEERecord:
    """OEE result for one machine and shift."""
    machine_id: str
    shift: str
    planned_production_min: float
    run_min: float
    total_count: int
    good_count: int
    rejected_count: int
    availability: float
    performance: float
    quality: float
    oee: float

    @classmethod
    def from_dict(cls, row):
        return cls(
            machine_id=row["machine_id"],
            shift=row["shift"],
            planned_production_min=float(row["planned_production_min"]),
            run_min=float(row["run_min"]),
            total_count=int(row["total_count"]),
            good_count=int(row["good_count"]),
            rejected_count=int(row["rejected_count"]),
            availability=float(row["availability"]),
            performance=float(row["performance"]),
            quality=float(row["quality"]),
            oee=float(row["oee"]),
        )


@dataclass
class StopRecord:
    stop_id: str
    machine_id: str
    start_ts: str
    end_ts: str
    duration_s: int
    stop_type: str
    is_minor: bool

    @classmethod
    def from_dict(cls, row):
        return cls(
            stop_id=row["stop_id"], machine_id=row["machine_id"],
            start_ts=row["start_ts"], end_ts=row["end_ts"],
            duration_s=int(row["duration_s"]), stop_type=row["stop_type"],
            is_minor=row["is_minor"].lower() == "true",
        )


@dataclass
class ClassifiedStop:
    stop_id: str
    machine_id: str
    start_ts: str
    end_ts: str
    duration_s: int
    stop_type: str
    category: str
    reason_code: str
    classified_by: str
    classification_status: str

    @classmethod
    def from_dict(cls, row):
        return cls(
            stop_id=row["stop_id"], machine_id=row["machine_id"],
            start_ts=row["start_ts"], end_ts=row["end_ts"],
            duration_s=int(row["duration_s"]), stop_type=row["stop_type"],
            category=row["category"], reason_code=row["reason_code"],
            classified_by=row["classified_by"],
            classification_status=row["classification_status"],
        )


@dataclass
class DataGap:
    machine_id: str
    gap_start: str
    gap_end: str
    gap_duration_s: int
    status: str
    alert: str

    @classmethod
    def from_dict(cls, row):
        return cls(
            machine_id=row["machine_id"], gap_start=row["gap_start"],
            gap_end=row["gap_end"], gap_duration_s=int(row["gap_duration_s"]),
            status=row["status"], alert=row["alert"],
        )


@dataclass
class CounterReset:
    machine_id: str
    timestamp: str
    previous_count: int
    current_count: int
    production_increment: int
    event_type: str

    @classmethod
    def from_dict(cls, row):
        return cls(
            machine_id=row["machine_id"], timestamp=row["timestamp"],
            previous_count=int(row["previous_count"]),
            current_count=int(row["current_count"]),
            production_increment=int(row["production_increment"]),
            event_type=row["event_type"],
        )
