from datetime import datetime, date, time, timedelta, timezone
from zoneinfo import ZoneInfo

from flask import current_app

from api.extensions import db
from api.models import (
    MachineStateTS,
    StopEvent,
    DataGap,
    OeeShift
)


def to_utc_naive(local_datetime):
    """Convert plant-local time to UTC for MySQL DATETIME."""
    return local_datetime.astimezone(
        timezone.utc
    ).replace(tzinfo=None)


def get_shift_window(shift_date, shift_name):
    """Return the UTC start and end of a shift."""

    plant_timezone = ZoneInfo(
        current_app.config["TIMEZONE"]
    )

    shift_times = {
        "A": ("06:00", "14:00"),
        "B": ("14:00", "22:00"),
        "C": ("22:00", "06:00")
    }

    start_time, end_time = shift_times[shift_name]

    start_local = datetime.combine(
        shift_date,
        time.fromisoformat(start_time),
        tzinfo=plant_timezone
    )

    end_date = shift_date

    if shift_name == "C":
        end_date += timedelta(days=1)

    end_local = datetime.combine(
        end_date,
        time.fromisoformat(end_time),
        tzinfo=plant_timezone
    )

    return (
        to_utc_naive(start_local),
        to_utc_naive(end_local)
    )


def calculate_production_counts(readings):
    """Calculate total and good production increments."""

    readings.sort(key=lambda reading: reading.ts)

    total_count = 0
    good_count = 0

    if len(readings) < 2:
        return total_count, good_count

    previous = readings[0]

    for current in readings[1:]:

        # Handle total counter reset
        if current.total_count < previous.total_count:
            total_increment = current.total_count
        else:
            total_increment = (
                current.total_count - previous.total_count
            )

        # Handle good counter reset
        if current.good_count < previous.good_count:
            good_increment = current.good_count
        else:
            good_increment = (
                current.good_count - previous.good_count
            )

        total_count += total_increment
        good_count += good_increment

        previous = current

    return total_count, good_count


def calculate_overlap(start1, end1, start2, end2):
    """Calculate overlapping seconds between two time intervals."""

    overlap_start = max(start1, start2)
    overlap_end = min(end1, end2)

    if overlap_end <= overlap_start:
        return 0

    return int((overlap_end - overlap_start).total_seconds())


def calculate_shift_oee(machine, shift_start, shift_end):

    machine_id = machine.machine_id
    ideal_cycle_s = float(machine.ideal_cycle_s)

    # Readings within this shift
    shift_readings = MachineStateTS.query.filter(
        MachineStateTS.machine_id == machine_id,
        MachineStateTS.ts >= shift_start,
        MachineStateTS.ts < shift_end
    ).order_by(
        MachineStateTS.ts.asc()
    ).all()

    if not shift_readings:
        return None

    # Get the last reading before this shift
    previous_reading = MachineStateTS.query.filter(
        MachineStateTS.machine_id == machine_id,
        MachineStateTS.ts < shift_start
    ).order_by(
        MachineStateTS.ts.desc()
    ).first()

    count_readings = []

    if previous_reading is not None:
        count_readings.append(previous_reading)

    count_readings.extend(shift_readings)

    # Calculate total and good production
    total_count, good_count = calculate_production_counts(
        count_readings
    )

    observation_time = int(
        (shift_end - shift_start).total_seconds()
    )

    sample_interval = current_app.config[
        "SAMPLE_INTERVAL_SECONDS"
    ]

    # Calculate planned stop time
    planned_stop_time = sum(
        sample_interval
        for reading in shift_readings
        if reading.state == "PLANNED_STOP"
    )

    # Calculate data gap time
    data_gaps = DataGap.query.filter(
        DataGap.machine_id == machine_id,
        DataGap.start_ts < shift_end,
        DataGap.end_ts > shift_start
    ).all()

    gap_time = sum(
        calculate_overlap(
            gap.start_ts,
            gap.end_ts,
            shift_start,
            shift_end
        )
        for gap in data_gaps
    )

    # Calculate major stop time
    stop_events = StopEvent.query.filter(
        StopEvent.machine_id == machine_id,
        StopEvent.start_ts < shift_end,
        StopEvent.end_ts.isnot(None),
        StopEvent.end_ts > shift_start
    ).all()

    major_stop_time = sum(
        calculate_overlap(
            stop.start_ts,
            stop.end_ts,
            shift_start,
            shift_end
        )
        for stop in stop_events
        if not stop.is_minor
    )

    # Calculate planned production and run time
    planned_production_time = (
        observation_time - planned_stop_time - gap_time
    )

    run_time = planned_production_time - major_stop_time

    if planned_production_time < 0 or run_time < 0:
        raise ValueError(
            "Calculated production time cannot be negative"
        )

    # Calculate OEE factors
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
        "planned_min": round(planned_production_time / 60, 2),
        "run_min": round(run_time / 60, 2),
        "total_count": total_count,
        "good_count": good_count,
        "availability": round(availability, 4),
        "performance": round(performance, 4),
        "quality": round(quality, 4),
        "oee": round(oee, 4)
    }


def generate_oee(machine, from_date, to_date):

    results = []
    current_date = from_date

    while current_date <= to_date:

        for shift_name in ("A", "B", "C"):

            shift_start, shift_end = get_shift_window(
                current_date,
                shift_name
            )

            metrics = calculate_shift_oee(
                machine,
                shift_start,
                shift_end
            )

            if metrics is None:
                continue

            existing_record = OeeShift.query.filter_by(
                machine_id=machine.machine_id,
                shift_date=current_date,
                shift=shift_name
            ).first()

            if existing_record is None:
                existing_record = OeeShift(
                    machine_id=machine.machine_id,
                    shift_date=current_date,
                    shift=shift_name
                )
                db.session.add(existing_record)

            for field, value in metrics.items():
                setattr(existing_record, field, value)

            results.append(existing_record)

        current_date += timedelta(days=1)

    db.session.commit()

    return results