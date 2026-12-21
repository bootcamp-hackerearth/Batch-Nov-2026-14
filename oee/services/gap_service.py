from datetime import timedelta
from database_models import MachineStateTS, DataGap, StopEvent
GAP_THRESHOLD_SECONDS = 2

def detect_data_gaps(db):
    readings = (
        db.query(MachineStateTS)
        .order_by(
            MachineStateTS.machine_id.asc(),
            MachineStateTS.ts.asc()
        )
        .all()
    )
    previous_readings = {}   # a dictionary that stores most recently processed reading for each machine
    new_gaps = []  # a list that temporarily store newly detected gaps
    for reading in readings:
        machine_id = reading.machine_id
        previous = previous_readings.get(machine_id)
        if previous is None:
            previous_readings[machine_id] = reading
            continue
        previous_time = previous.ts
        current_time = reading.ts
        time_difference = (
            current_time - previous_time
        ).total_seconds()
        # check whether the interval exceeds the expected interval
        if time_difference > GAP_THRESHOLD_SECONDS:
            # Actual missing interval:
            # Start at the first missing second.
            # End at the timestamp of the next received reading.
            gap_start = previous_time + timedelta(seconds=1)
            gap_end = current_time
            gap_duration = (
                gap_end - gap_start
            ).total_seconds()
            # Check whether a machine stop overlaps the missing interval
            existing_stop = (
                db.query(StopEvent)
                .filter(
                    StopEvent.machine_id == machine_id,
                    StopEvent.start_ts < gap_end,
                    StopEvent.end_ts > gap_start
                )
                .first()
            )
            # Do not consider machine stop intervals as data gaps
            if existing_stop is None:
                # Check whether this gap already exists
                existing_gap = (
                    db.query(DataGap)
                    .filter_by(
                        machine_id=machine_id,
                        start_ts=gap_start,
                        end_ts=gap_end
                    )
                    .first()
                )
                if existing_gap is None:
                    gap = DataGap(
                        machine_id=machine_id,
                        start_ts=gap_start,
                        end_ts=gap_end,
                        status="unknown"
                    )
                    new_gaps.append(gap)
        previous_readings[machine_id] = reading
    try:
        db.add_all(new_gaps)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return {
        "message": "Data gap detection completed",
        "new_gaps_detected": len(new_gaps)
    }


def get_all_data_gaps(db):
    gaps = (
        db.query(DataGap)
        .order_by(DataGap.start_ts.desc())
        .all()
    )
    result = []
    for gap in gaps:
        duration = (
            gap.end_ts - gap.start_ts
        ).total_seconds()
        result.append({
            "gap_id": gap.gap_id,
            "machine_id": gap.machine_id,
            "start_ts": gap.start_ts.isoformat(),
            "end_ts": gap.end_ts.isoformat(),
            "duration_s": duration,
            "status": gap.status.upper()
        })
    return result