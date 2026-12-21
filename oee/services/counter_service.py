from database_models import MachineStateTS, CounterEvent

def get_counter_events(db, machine_id=None):
    query = db.query(MachineStateTS)
    if machine_id:
        query = query.filter(
            MachineStateTS.machine_id == machine_id
        )
    readings = (
        query
        .order_by(
            MachineStateTS.machine_id.asc(),
            MachineStateTS.ts.asc()
        )
        .all()
    )
    previous_counts = {}
    counter_events = []
    new_events = []
    for reading in readings:
        current_count = reading.total_count
        machine = reading.machine_id
        previous_count = previous_counts.get(machine)
        if (
            previous_count is not None
            and current_count < previous_count
        ):
            counter_events.append({
                "machine_id": machine,
                "timestamp": reading.ts.isoformat(),
                "previous_count": previous_count,
                "current_count": current_count,
                "increment": current_count,
                "event": "counter_reset"
            })
            existing_event = (
                db.query(CounterEvent)
                .filter_by(
                    machine_id=machine,
                    ts=reading.ts
                )
                .first()
            )
            if existing_event is None:
                new_events.append(
                    CounterEvent(
                        machine_id=machine,
                        ts=reading.ts,
                        event="counter_reset"
                    )
                )
        previous_counts[machine] = current_count
    try:
        db.add_all(new_events)
        db.commit()
    except Exception:
        db.rollback()
        raise
    return {
        "count": len(counter_events),
        "counter_events": counter_events
    }