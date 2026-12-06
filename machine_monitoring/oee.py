from datetime import datetime, timedelta
from .config import SAMPLE_INTERVAL_SECONDS
from .counters import calculate_production_counts
from .decorators import log_execution_time

def calculate_gap_time(
    machine_id: str,
    data_gaps: list[dict],
    start_time: datetime,
    end_time: datetime
) -> int:

    gap_time = 0

    for gap in data_gaps:
        if gap["machine_id"] != machine_id:
            continue

        gap_start = datetime.fromisoformat(gap["start_ts"])
        gap_end = datetime.fromisoformat(gap["end_ts"])

        overlap_start = max(start_time, gap_start)
        overlap_end = min(end_time, gap_end)

        if overlap_end > overlap_start:
            gap_time += int(
                (overlap_end - overlap_start).total_seconds()
            )

    return gap_time


def calculate_major_stop_time(
    machine_id: str,
    stop_events: list[dict],
    start_time: datetime,
    end_time: datetime
) -> int:

    major_stop_time = 0

    for event in stop_events:
        if event["machine_id"] != machine_id or event["is_minor"]:
            continue

        if "start_ts" not in event or "end_ts" not in event:
            continue

        stop_start = datetime.fromisoformat(event["start_ts"])
        stop_end = datetime.fromisoformat(event["end_ts"])

        overlap_start = max(start_time, stop_start)
        overlap_end = min(end_time, stop_end)

        if overlap_end > overlap_start:
            major_stop_time += int(
                (overlap_end - overlap_start).total_seconds()
            )

    return major_stop_time


def calculate_oee_metrics(
    ideal_cycle_s: int,
    planned_production_time: int,
    run_time: int,
    total_count: int,
    good_count: int
) -> dict:

    if run_time < 0:
        raise ValueError("Calculated run time cannot be negative.")

    if good_count > total_count:
        raise ValueError("Good count cannot exceed total count.")

    availability = (
        run_time / planned_production_time
        if planned_production_time > 0 else 0
    )

    performance = (
        (ideal_cycle_s * total_count) / run_time
        if run_time > 0 else 0
    )

    quality = (
        good_count / total_count
        if total_count > 0 else 0
    )

    oee = availability * performance * quality

    return {
        "availability": round(availability * 100, 1),
        "performance": round(performance * 100, 1),
        "quality": round(quality * 100, 1),
        "oee": round(oee * 100, 1)
    }

@log_execution_time("Shift OEE Calculation")
def calculate_shift_oee(
    machine: dict,
    readings: list[dict],
    stop_events: list[dict],
    data_gaps: list[dict],
    shift_start: datetime,
    shift_end: datetime
) -> dict:

    machine_id = machine["machine_id"]
    ideal_cycle_s = machine["ideal_cycle_s"]

    if shift_end <= shift_start:
        raise ValueError("Shift end must be after shift start.")

    if ideal_cycle_s <= 0:
        raise ValueError("Ideal cycle time must be greater than zero.")

    machine_readings = [
        reading for reading in readings
        if reading["machine_id"] == machine_id
    ]

    machine_readings.sort(key=lambda reading: reading["ts"])

    if not machine_readings:
        raise ValueError("No production readings found for this machine.")

    shift_readings = [
        reading for reading in machine_readings
        if shift_start <= datetime.fromisoformat(reading["ts"]) < shift_end
    ]

    if not shift_readings:
        raise ValueError("No readings found for this shift.")

    observation_time = int(
        (shift_end - shift_start).total_seconds()
    )

    planned_stop_time = sum(
        SAMPLE_INTERVAL_SECONDS
        for reading in shift_readings
        if reading["state"] == "PLANNED_STOP"
    )

    gap_time = calculate_gap_time(
        machine_id,
        data_gaps,
        shift_start,
        shift_end
    )

    planned_production_time = (
        observation_time - planned_stop_time - gap_time
    )

    major_stop_time = calculate_major_stop_time(
        machine_id,
        stop_events,
        shift_start,
        shift_end
    )

    run_time = planned_production_time - major_stop_time

    previous_readings = [
        reading for reading in machine_readings
        if datetime.fromisoformat(reading["ts"]) < shift_start
    ]

    count_readings = []

    if previous_readings:
        count_readings.append(previous_readings[-1])

    count_readings.extend(shift_readings)

    total_count, good_count, counter_events = (
        calculate_production_counts(count_readings, machine_id)
    )

    metrics = calculate_oee_metrics(
        ideal_cycle_s,
        planned_production_time,
        run_time,
        total_count,
        good_count
    )

    return {
        "machine_id": machine_id,
        "shift_start": shift_start.isoformat(),
        "shift_end": shift_end.isoformat(),
        "observation_time_min": round(observation_time / 60, 2),
        "planned_production_time_min": round(
            planned_production_time / 60, 2
        ),
        "run_time_min": round(run_time / 60, 2),
        "major_stop_time_min": round(major_stop_time / 60, 2),
        "data_gap_time_min": round(gap_time / 60, 2),
        "total_count": total_count,
        "good_count": good_count,
        "counter_events": counter_events,
        **metrics
    }


def calculate_oee(
    machine: dict,
    readings: list[dict],
    stop_events: list[dict],
    data_gaps: list[dict]
) -> dict:

    """Calculate OEE for the complete available observation period."""

    machine_id = machine["machine_id"]
    ideal_cycle_s = machine["ideal_cycle_s"]
    if ideal_cycle_s <= 0:
        raise ValueError("Ideal cycle time must be greater than zero.")

    machine_readings = [
        reading for reading in readings
        if reading["machine_id"] == machine_id
    ]

    if not machine_readings:
        raise ValueError("No production readings found for this machine.")

    machine_readings.sort(key=lambda reading: reading["ts"])

    start_time = datetime.fromisoformat(machine_readings[0]["ts"])

    end_time = (
        datetime.fromisoformat(machine_readings[-1]["ts"])
        + timedelta(seconds=SAMPLE_INTERVAL_SECONDS)
    )

    observation_time = int(
        (end_time - start_time).total_seconds()
    )

    planned_stop_time = sum(
        SAMPLE_INTERVAL_SECONDS
        for reading in machine_readings
        if reading["state"] == "PLANNED_STOP"
    )

    off_time = sum(
        SAMPLE_INTERVAL_SECONDS
        for reading in machine_readings
        if reading["state"] == "OFF"
    )

    gap_time = calculate_gap_time(
        machine_id,
        data_gaps,
        start_time,
        end_time
    )

    planned_production_time = (
        observation_time - planned_stop_time - off_time - gap_time
    )

    major_stop_time = calculate_major_stop_time(
        machine_id,
        stop_events,
        start_time,
        end_time
    )

    run_time = planned_production_time - major_stop_time

    total_count, good_count, counter_events = (
        calculate_production_counts(machine_readings, machine_id)
    )

    metrics = calculate_oee_metrics(
        ideal_cycle_s,
        planned_production_time,
        run_time,
        total_count,
        good_count
    )

    return {
        "machine_id": machine_id,
        "observation_time_min": round(observation_time / 60, 2),
        "planned_production_time_min": round(
            planned_production_time / 60, 2
        ),
        "run_time_min": round(run_time / 60, 2),
        "major_stop_time_min": round(major_stop_time / 60, 2),
        "data_gap_time_min": round(gap_time / 60, 2),
        "total_count": total_count,
        "good_count": good_count,
        "counter_events": counter_events,
        **metrics
    }
