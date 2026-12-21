from database_models import MachineStateTS, StopEvent
MINOR_STOP_SECONDS = 15

def detect_and_store_stops(db):
    # read machine readings from the database MachineStateTS
    records = (
        db.query(MachineStateTS).order_by(MachineStateTS.machine_id, MachineStateTS.ts).all()   # sort the record first with machine id then by timestamp within each machine
    )
    # group records by machine
    machines = {}
    for record in records:
        machine_id = record.machine_id
        machines.setdefault(machine_id, []).append(record)  # setdefault check if id already exists
    stop_records = []  # store newly detected stopevents that will be inserted into database
    open_stops = 0
    # process each machine separately
    for machine_id, machine_records in machines.items():
        machine_records.sort(key = lambda record: record.ts)
        stop_start = None   # tracks when a machine stop begins
        for record in machine_records:
            state = record.state
            timestamp = record.ts
            # stop begins
            if state == "STOP" and stop_start is None:
                stop_start = timestamp
            # stop ends
            elif state == "RUN" and stop_start is not None:
                duration = int(
                    (timestamp - stop_start).total_seconds()
                )
                # classify stop
                is_minor = duration < MINOR_STOP_SECONDS
                # check whether stop is already stored
                existing_stop = (
                    db.query(StopEvent)
                    .filter_by(
                        machine_id = machine_id,
                        start_ts = stop_start
                    )
                    .first()
                )
                if existing_stop is None:
                    stop_record = StopEvent(
                        machine_id = machine_id,
                        start_ts = stop_start,
                        end_ts = timestamp,
                        duration_s = duration,
                        is_minor = is_minor
                    )
                    stop_records.append(stop_record)
                # reset stop_start for next stop
                stop_start = None
        # count only stops that remain open after all readings
        if stop_start is not None:
            open_stops += 1
    # save all detected stops after processing very machine
    try:
        db.add_all(stop_records)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return {
        "detected": len(stop_records),
        "open_stops": open_stops
    }


def get_stop_records(db, machine_id=None, unclassified=False):
    query = db.query(StopEvent)
    # filter by machine id if provided
    if machine_id:
        query = query.filter(StopEvent.machine_id == machine_id)
    # Only unclassified major stops
    if unclassified:
        query = query.filter(
            StopEvent.category.is_(None),
            StopEvent.is_minor.is_(False)
        )
    stops = query.order_by(StopEvent.start_ts.desc()).all()
    return [
        {
            "stop_id": stop.stop_id,
            "machine_id": stop.machine_id,
            "start_ts": stop.start_ts.isoformat(),
            "end_ts": stop.end_ts.isoformat(),
            "duration_s": stop.duration_s,
            "is_minor": stop.is_minor,
            "category": stop.category,
            "reason_code": stop.reason_code,
            "classified_by": stop.classified_by
        }
        for stop in stops
    ]
    