
from datetime import datetime, timedelta

from .config import SAMPLE_INTERVAL_SECONDS
from .counters import calculate_production_counts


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

    gap_time = 0

    for gap in data_gaps:
        if gap["machine_id"] != machine_id:
            continue

        gap_start = datetime.fromisoformat(gap["start_ts"])
        gap_end = datetime.fromisoformat(gap["end_ts"])

        overlap_start = max(shift_start, gap_start)
        overlap_end = min(shift_end, gap_end)

        if overlap_end > overlap_start:
            gap_time += int(
                (overlap_end - overlap_start).total_seconds()
            )

    planned_production_time = (
        observation_time - planned_stop_time - gap_time
    )

    major_stop_time = 0

    for event in stop_events:
        if event["machine_id"] != machine_id or event["is_minor"]:
            continue

        if "start_ts" not in event or "end_ts" not in event:
            continue

        stop_start = datetime.fromisoformat(event["start_ts"])
        stop_end = datetime.fromisoformat(event["end_ts"])

        overlap_start = max(shift_start, stop_start)
        overlap_end = min(shift_end, stop_end)

        if overlap_end > overlap_start:
            major_stop_time += int(
                (overlap_end - overlap_start).total_seconds()
            )

    run_time = planned_production_time - major_stop_time

    if run_time < 0:
        raise ValueError("Calculated run time cannot be negative.")

    # Include the last reading before the shift as a counter baseline.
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
        "availability": round(availability * 100, 1),
        "performance": round(performance * 100, 1),
        "quality": round(quality * 100, 1),
        "oee": round(oee * 100, 1)
    }


def calculate_oee(machine, readings, stop_events):
    """Calculate OEE for the complete available observation period."""

    machine_id = machine["machine_id"]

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

    planned_production_time = (
        observation_time - planned_stop_time - off_time
    )

    major_stop_time = sum(
        event["duration_s"]
        for event in stop_events
        if event["machine_id"] == machine_id
        and not event["is_minor"]
    )

    run_time = planned_production_time - major_stop_time

    if run_time < 0:
        raise ValueError("Calculated run time cannot be negative.")

    total_count, good_count, counter_events = (
        calculate_production_counts(machine_readings, machine_id)
    )

    if good_count > total_count:
        raise ValueError("Good count cannot exceed total count.")

    availability = (
        run_time / planned_production_time
        if planned_production_time > 0 else 0
    )

    performance = (
        (machine["ideal_cycle_s"] * total_count) / run_time
        if run_time > 0 else 0
    )

    quality = (
        good_count / total_count
        if total_count > 0 else 0
    )

    oee = availability * performance * quality

    return {
        "machine_id": machine_id,
        "observation_time_min": round(observation_time / 60, 2),
        "planned_production_time_min": round(
            planned_production_time / 60, 2
        ),
        "run_time_min": round(run_time / 60, 2),
        "major_stop_time_min": round(major_stop_time / 60, 2),
        "total_count": total_count,
        "good_count": good_count,
        "counter_events": counter_events,
        "availability": round(availability * 100, 1),
        "performance": round(performance * 100, 1),
        "quality": round(quality * 100, 1),
        "oee": round(oee * 100, 1)
    }
