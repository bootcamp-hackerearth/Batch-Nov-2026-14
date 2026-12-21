
from datetime import datetime, timedelta

from api.extensions import db
from api.models import (
    Machine,
    MachineReading,
    StopEvent,
    DataGap,
    QualityReading,
    ShiftOee
)

SHIFT_SECONDS = 600
GAP_THRESHOLD = 6
STOP_THRESHOLD = 3

SHIFT_NAMES = {
    "A": 0,
    "B": 1,
    "C": 2
}


def get_shift_time(shift_name, shift_date):

    if shift_name not in SHIFT_NAMES:
        raise ValueError("Invalid shift name")

    shift_start = datetime.combine(
        shift_date,
        datetime.min.time()
    ).replace(hour=6)

    shift_start += timedelta(
        seconds=SHIFT_NAMES[shift_name] * SHIFT_SECONDS
    )

    shift_end = shift_start + timedelta(
        seconds=SHIFT_SECONDS
    )

    return shift_start, shift_end


def get_overlap_seconds(start, end, shift_start, shift_end):

    actual_start = max(start, shift_start)
    actual_end = min(end, shift_end)

    return max(
        0,
        (actual_end - actual_start).total_seconds()
    )


def calculate_production(machine_id, shift_start, shift_end):

    previous = MachineReading.query.filter(
        MachineReading.machine_id == machine_id,
        MachineReading.ts < shift_start
    ).order_by(
        MachineReading.ts.desc()
    ).first()

    readings = MachineReading.query.filter(
        MachineReading.machine_id == machine_id,
        MachineReading.ts >= shift_start,
        MachineReading.ts < shift_end
    ).order_by(
        MachineReading.ts.asc()
    ).all()

    if not readings:
        return 0, readings

    previous_count = (
        previous.total_count if previous else None
    )

    total_count = 0

    for reading in readings:

        current_count = reading.total_count

        if previous_count is not None:

            if current_count >= previous_count:
                produced = current_count - previous_count
            else:
                produced = current_count

            total_count += produced

        previous_count = current_count

    return total_count, readings


def calculate_stops(machine_id, shift_start, shift_end):

    stops = StopEvent.query.filter(
        StopEvent.machine_id == machine_id,
        StopEvent.start_ts < shift_end,
        StopEvent.end_ts.isnot(None),
        StopEvent.end_ts > shift_start
    ).all()

    major_stop_seconds = 0

    for stop in stops:

        duration = (
            stop.duration_s
            if stop.duration_s is not None
            else (stop.end_ts - stop.start_ts).total_seconds()
        )

        if duration >= STOP_THRESHOLD:

            major_stop_seconds += get_overlap_seconds(
                stop.start_ts,
                stop.end_ts,
                shift_start,
                shift_end
            )

    return major_stop_seconds


def calculate_gaps(machine_id, shift_start, shift_end):

    gaps = DataGap.query.filter(
        DataGap.machine_id == machine_id,
        DataGap.start_ts < shift_end,
        DataGap.end_ts.isnot(None),
        DataGap.end_ts > shift_start
    ).all()

    gap_seconds = 0

    for gap in gaps:

        gap_seconds += get_overlap_seconds(
            gap.start_ts,
            gap.end_ts,
            shift_start,
            shift_end
        )

    return gap_seconds


def calculate_planned_stops(readings, shift_start, shift_end):

    planned_seconds = 0

    for index, reading in enumerate(readings):

        if reading.state not in ("PLANNED_STOP", "OFF"):
            continue

        if index + 1 >= len(readings):
            continue

        next_reading = readings[index + 1]

        difference = (
            next_reading.ts - reading.ts
        ).total_seconds()

        if 0 < difference <= GAP_THRESHOLD:

            planned_seconds += get_overlap_seconds(
                reading.ts,
                next_reading.ts,
                shift_start,
                shift_end
            )

    return planned_seconds


def calculate_quality(machine_id, shift_start, shift_end):

    records = QualityReading.query.filter(
        QualityReading.machine_id == machine_id,
        QualityReading.ts >= shift_start,
        QualityReading.ts < shift_end
    ).all()

    inspected = sum(
        record.total_inspected for record in records
    )

    good_count = sum(
        record.good_count for record in records
    )

    quality = (
        good_count / inspected
        if inspected > 0 else 0
    )

    return good_count, quality


def calculate_shift_oee(machine_id, shift_name, shift_date):

    try:

        machine = db.session.get(Machine, machine_id)

        if machine is None:
            return {"message": "Machine not found"}

        shift_start, shift_end = get_shift_time(
            shift_name,
            shift_date
        )

        total_count, readings = calculate_production(
            machine_id,
            shift_start,
            shift_end
        )

        if not readings:
            return {"message": "No readings found for this shift"}

        major_stop_seconds = calculate_stops(
            machine_id,
            shift_start,
            shift_end
        )

        gap_seconds = calculate_gaps(
            machine_id,
            shift_start,
            shift_end
        )

        planned_stop_seconds = calculate_planned_stops(
            readings,
            shift_start,
            shift_end
        )

        good_count, quality = calculate_quality(
            machine_id,
            shift_start,
            shift_end
        )

        planned_seconds = max(
            0,
            SHIFT_SECONDS
            - planned_stop_seconds
            - gap_seconds
        )

        run_seconds = max(
            0,
            planned_seconds - major_stop_seconds
        )

        availability = (
            run_seconds / planned_seconds
            if planned_seconds > 0 else 0
        )

        ideal_cycle = float(machine.ideal_cycle_s)

        performance = (
            ideal_cycle * total_count / run_seconds
            if run_seconds > 0 else 0
        )

        oee_value = availability * performance * quality

        availability = round(availability * 100, 2)
        performance = round(performance * 100, 2)
        quality = round(quality * 100, 2)
        oee_value = round(oee_value * 100, 2)

        record = ShiftOee.query.filter_by(
            machine_id=machine_id,
            shift_name=shift_name,
            shift_date=shift_date
        ).first()

        if record is None:

            record = ShiftOee(
                machine_id=machine_id,
                shift_name=shift_name,
                shift_date=shift_date
            )

            db.session.add(record)

        record.total_count = total_count
        record.good_count = good_count
        record.availability = availability
        record.performance = performance
        record.quality = quality
        record.oee = oee_value

        db.session.commit()

        return {
            "machine_id": machine_id,
            "shift_name": shift_name,
            "shift_date": str(shift_date),
            "total_count": total_count,
            "good_count": good_count,
            "major_stop_seconds": major_stop_seconds,
            "gap_seconds": gap_seconds,
            "planned_stop_seconds": planned_stop_seconds,
            "run_seconds": run_seconds,
            "availability": availability,
            "performance": performance,
            "quality": quality,
            "oee": oee_value
        }

    except Exception:
        db.session.rollback()
        raise
