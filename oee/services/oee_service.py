from datetime import datetime, date, time, timedelta, timezone
from zoneinfo import ZoneInfo
from database_models import (Machine,MachineStateTS,StopEvent,DataGap,OeeShift)

# 60 seconds = 1 simulated shift
SHIFT_DURATION_MIN = 1
REJECTED_COUNT = 10
IST = ZoneInfo("Asia/Kolkata")

def get_shift_info(timestamp):
    """Convert UTC timestamp to IST and determine shift."""
    if timestamp.tzinfo is None:
        timestamp = timestamp.replace(tzinfo=timezone.utc)
    local_time = timestamp.astimezone(IST)
    hour = local_time.hour
    if 6 <= hour < 14:
        shift = "A"
        shift_date = local_time.date()
    elif 14 <= hour < 22:
        shift = "B"
        shift_date = local_time.date()
    else:
        shift = "C"
        if hour < 6:
            shift_date = local_time.date() - timedelta(days=1)
        else:
            shift_date = local_time.date()
    return shift, shift_date

def get_shift_boundaries(shift_date, shift):
    """Return shift boundaries as naive UTC datetimes."""
    if shift == "A":
        start = datetime.combine(
            shift_date, time(6, 0), tzinfo=IST
        )
        end = datetime.combine(
            shift_date, time(14, 0), tzinfo=IST
        )
    elif shift == "B":
        start = datetime.combine(
            shift_date, time(14, 0), tzinfo=IST
        )
        end = datetime.combine(
            shift_date, time(22, 0), tzinfo=IST
        )
    else:
        start = datetime.combine(
            shift_date, time(22, 0), tzinfo=IST
        )
        end = datetime.combine(
            shift_date + timedelta(days=1),
            time(6, 0),
            tzinfo=IST
        )
    start_utc = start.astimezone(timezone.utc).replace(tzinfo=None)
    end_utc = end.astimezone(timezone.utc).replace(tzinfo=None)
    return start_utc, end_utc

def calculate_total_count(records):
    """Calculate production count while handling counter resets."""
    total_count = 0
    previous_count = None
    for record in records:
        current_count = record.total_count
        if previous_count is not None:
            if current_count >= previous_count:
                increment = current_count - previous_count
            else:
                # Counter reset
                increment = current_count
            total_count += increment
        previous_count = current_count
    return total_count

def calculate_interval_minutes(
    start_ts, end_ts, shift_start, shift_end
):
    """Calculate interval duration within shift boundaries."""
    interval_start = max(start_ts, shift_start)
    interval_end = min(end_ts, shift_end)
    if interval_end <= interval_start:
        return 0
    return (
        (interval_end - interval_start).total_seconds() / 60
    )

def calculate_oee_for_shift(db,machine_id,shift_date,shift,records,ideal_cycle_s):
    shift_start, shift_end = get_shift_boundaries(
        shift_date, shift
    )
    # 1. Production count
    total_count = calculate_total_count(records)
    rejected_count = REJECTED_COUNT
    good_count = max(0, total_count - rejected_count)
    # 2. Calculate planned stop duration
    planned_stop_min = 0
    for index in range(len(records) - 1):
        current = records[index]
        following = records[index + 1]
        if current.state == "PLANNED_STOP":
            planned_stop_min += calculate_interval_minutes(
                current.ts,
                following.ts,
                shift_start,
                shift_end
            )
    # 3. Calculate data gap duration
    gaps = (
        db.query(DataGap)
        .filter(
            DataGap.machine_id == machine_id,
            DataGap.start_ts < shift_end,
            DataGap.end_ts > shift_start
        )
        .all()
    )
    gap_min = sum(
        calculate_interval_minutes(
            gap.start_ts,
            gap.end_ts,
            shift_start,
            shift_end
        )
        for gap in gaps
    )
    # 4. Planned production time
    # Exclude planned stops and data gaps
    planned_min = max(
        0,
        SHIFT_DURATION_MIN - planned_stop_min - gap_min
    )
    # 5. Calculate major stop duration
    major_stops = (
        db.query(StopEvent)
        .filter(
            StopEvent.machine_id == machine_id,
            StopEvent.is_minor.is_(False),
            StopEvent.start_ts < shift_end,
            StopEvent.end_ts > shift_start
        )
        .all()
    )
    major_stop_min = sum(
        calculate_interval_minutes(
            stop.start_ts,
            stop.end_ts,
            shift_start,
            shift_end
        )
        for stop in major_stops
    )
    # 6. Calculate run time
    run_min = max(
        0,
        planned_min - major_stop_min
    )
    # 7. Availability
    availability = (
        run_min / planned_min
        if planned_min > 0 else 0
    )
    # 8. Performance
    performance = (
        (float(ideal_cycle_s) * total_count / 60) / run_min
        if run_min > 0 and ideal_cycle_s is not None else 0
    )
    # 9. Quality
    quality = (
        good_count / total_count
        if total_count > 0 else 0
    )
    # 10. OEE
    oee = availability * performance * quality
    # 11. Save or update OEE record
    existing_record = db.get(
        OeeShift,
        (machine_id, shift_date, shift)
    )
    if existing_record:
        existing_record.planned_min = round(planned_min, 2)
        existing_record.run_min = round(run_min, 2)
        existing_record.total_count = total_count
        existing_record.good_count = good_count
        existing_record.availability = round(availability, 4)
        existing_record.performance = round(performance, 4)
        existing_record.quality = round(quality, 4)
        existing_record.oee = round(oee, 4)
    else:
        oee_record = OeeShift(
            machine_id=machine_id,
            shift_date=shift_date,
            shift=shift,
            planned_min=round(planned_min, 2),
            run_min=round(run_min, 2),
            total_count=total_count,
            good_count=good_count,
            availability=round(availability, 4),
            performance=round(performance, 4),
            quality=round(quality, 4),
            oee=round(oee, 4)
        )
        db.add(oee_record)
    return {
        "machine_id": machine_id,
        "shift_date": shift_date.isoformat(),
        "shift": shift,
        "planned_min": round(planned_min, 4),
        "run_min": round(run_min, 4),
        "total_count": total_count,
        "good_count": good_count,
        "rejected_count": rejected_count,
        "availability": round(availability, 4),
        "performance": round(performance, 4),
        "quality": round(quality, 4),
        "oee": round(oee, 4)
    }

def calculate_oee(db):
    machines = db.query(Machine).all()
    results = []
    try:
        for machine in machines:
            records = (
                db.query(MachineStateTS)
                .filter(
                    MachineStateTS.machine_id == machine.machine_id
                )
                .order_by(MachineStateTS.ts.asc())
                .all()
            )
            if not records:
                continue
            # Group readings by shift and shift date
            shift_groups = {}
            for record in records:
                shift, shift_date = get_shift_info(record.ts)
                key = (shift_date, shift)
                shift_groups.setdefault(key, []).append(record)
            for (shift_date, shift), shift_records in shift_groups.items():
                result = calculate_oee_for_shift(
                    db,
                    machine.machine_id,
                    shift_date,
                    shift,
                    shift_records,
                    machine.ideal_cycle_s
                )
                results.append(result)
        db.commit()
        return {
            "message": "OEE calculation completed",
            "count": len(results),
            "oee_records": results
        }
    except Exception:
        db.rollback()
        raise